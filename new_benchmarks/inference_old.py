import os
import sys
import argparse
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns
import requests
from PIL import Image
from io import BytesIO
from sklearn.metrics import confusion_matrix, classification_report
import torch
import torch.nn as nn
import torch.nn.functional as F
import json
from transformers import PretrainedConfig
from rshf.taxabind import TaxaBind
from imagebind import data as _data
from imagebind.models import imagebind_model
from imagebind.models.imagebind_model import ModalityType
import open_clip
import concurrent.futures

# ================================
# Sampling and data loading
# ================================

def sample_100_rows(group):
    if len(group) < 100:
        return group.sample(n=100, replace=True)
    else:
        return group.sample(n=100)

def load_data(csv_file, similar_species):
    df = pd.read_csv(csv_file)
    df = df.sort_values(by='file_name')
    df = df[df['species'].isin(similar_species)]
    df = df.groupby('species', group_keys=False).apply(sample_100_rows)

    text_data = df['species'].tolist()
    image_folder = "images/"
    file_names = df['file_name'].tolist()
    image_paths_data = [os.path.join(image_folder, img) for img in file_names]
    location_data = df[["decimalLatitude", "decimalLongitude"]].values.tolist()
    date_data = df["dayOfYear"].values.tolist()

    return text_data, image_paths_data, location_data, date_data

# ================================
# Plotting & Evaluation
# ================================

def compute_topk_accuracy(similarity_scores, labels, top_k=1):
    similarity_scores = torch.tensor(similarity_scores)
    top_k_preds = torch.topk(similarity_scores, k=top_k, dim=-1).indices
    correct = top_k_preds.eq(labels.view(-1, 1)).any(dim=1)
    accuracy = correct.float().mean().item() * 100
    return accuracy

def plot(similarity_scores, text_data, sample_species, model_name, model_scores, model_data):
    unique_species = list(set(text_data))
    species_to_index = {species: idx for idx, species in enumerate(unique_species)}
    ground_truth_labels = [species_to_index[species] for species in text_data]
    labels = torch.tensor(ground_truth_labels)

    top1_acc = compute_topk_accuracy(similarity_scores, labels, top_k=1)
    top3_acc = compute_topk_accuracy(similarity_scores, labels, top_k=3) if len(unique_species) > 3 else 0
    top5_acc = compute_topk_accuracy(similarity_scores, labels, top_k=5) if len(unique_species) > 5 else 0

    top1_preds = torch.argmax(torch.tensor(similarity_scores), dim=-1)
    conf_matrix = confusion_matrix(ground_truth_labels, top1_preds.cpu().numpy())

    class_report = classification_report(
        ground_truth_labels,
        top1_preds.cpu().numpy(),
        target_names=unique_species,
        digits=4,
        output_dict=True
    )
    class_report['top1'] = top1_acc
    class_report['top3'] = top3_acc
    class_report['top5'] = top5_acc

    df_class_report = pd.DataFrame(class_report).transpose()
    os.makedirs("output", exist_ok=True)
    df_class_report.to_csv(
        f"output/classification_report_{model_name}_{model_scores}{model_data}_{sample_species.replace(' ', '_')}.csv",
        index=True
    )

    plt.figure(figsize=(9, len(unique_species)*0.9))
    sns.heatmap(conf_matrix, annot=True, fmt="d", cmap="Blues",
                xticklabels=unique_species, yticklabels=unique_species, cbar=False)
    plt.xlabel("Predicted Labels")
    plt.ylabel("True Labels")
    plt.xticks(rotation=45, ha="right")
    plt.title(f"{model_name} {model_scores}{model_data} for $\it{{{str.split(sample_species)[0]}}}$ $\it{{{str.split(sample_species)[1]}}}$ Confusion Matrix")
    plt.savefig(
        f"output/conf_matrix_{model_name}_{model_scores}{model_data}_{sample_species.replace(' ', '_')}.png",
        dpi=300, bbox_inches="tight"
    )
    plt.clf()
    plt.close()

# ================================
# Model loading and inference
# ================================

#TaxatBind
import torch
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from transformers import PretrainedConfig
from rshf.taxabind import TaxaBind
#ImageBind
from imagebind import data as _data
import torch
from imagebind.models import imagebind_model
from imagebind.models.imagebind_model import ModalityType
#CLIP
import open_clip
import json
import concurrent.futures

def load_model(load_model_name, config_clip, text_data, image_path_data, location_data, date_data, device):
    
    if 'MultimodalBio' in load_model_name:

         # ✅ Instantiate TaxaBind model (without eval mode)
        config = PretrainedConfig.from_pretrained("MVRL/taxabind-config")
        model = TaxaBind(config)

        location_encoder = model.get_location_encoder().to(device)
        location_encoder.eval() 

        if "BioTroveCLIP" in load_model_name:
            # Load config and checkpoint
            with open(config_clip['config_path'], 'r') as f:
                open_clip_config = json.load(f)
            model, preprocess_train, preprocess_val = open_clip.create_model_and_transforms(
                config_clip['model_name'], pretrained=None
            )
            checkpoint = torch.load(config_clip['checkpoint_path'], map_location='cpu')
            state_dict = {
                k.replace('module.', ''): v for k, v in checkpoint['state_dict'].items()
            }
            model.load_state_dict(state_dict)
            tokenizer = open_clip.get_tokenizer(config_clip['model_name'])
        else:
            model_clip, preprocess_train, preprocess_val = open_clip.create_model_and_transforms(
                    config_clip['model_name']
                )
            tokenizer = open_clip.get_tokenizer(config_clip['model_name'])
      
        model_clip.to(device)
        model_clip.eval()

        class DateEncoder(nn.Module):
            def __init__(self, output_dim=512):
                super().__init__()
                self.projection = nn.Linear(2, output_dim)  # Project (sin, cos) → 512D

            def forward(self, dates):
                """
                Encode dates using sin-cos positional encoding and project to output_dim.
                :param dates: Tensor of shape (batch_size,)
                :return: Tensor of shape (batch_size, output_dim)
                """
                dates = dates.float()
                sin_enc = torch.sin(2 * np.pi * dates / 365)
                cos_enc = torch.cos(2 * np.pi * dates / 365)
                date_embedding = torch.stack((sin_enc, cos_enc), dim=-1)  # Shape: (batch_size, 2)
                
                return self.projection(date_embedding)  # Project to (batch_size, 512)

        # Instantiate date encoder and move to device
        date_encoder = DateEncoder(output_dim=512).to(device)

        # Modify function to preprocess dates
        def load_and_transform_date_data(date_data, device):
            date_tensor = torch.tensor(date_data, dtype=torch.float32, device=device)
            return date_encoder(date_tensor)
        
        # Load and preprocess images
        def load_and_transform_images(image_paths, preprocess_train):
            images = []
            for path in image_paths:
                try:
                    image = Image.open(path).convert("RGB")  # Ensure 3-channel RGB
                    image = preprocess_train(image)  # Apply CLIP transformations
                    images.append(image)
                except Exception as e:
                    print(f"Skipping {path}: {e}")  # Handle corrupted images
            # Stack into a batch tensor
            image_tensor = torch.stack(images).to(device)
            return image_tensor
        
        def load_and_transform_location_data(location_data, device):
            return torch.tensor(location_data, dtype=torch.float32, device=device)
        
        def load_and_transform_env_data(date_data, device):
            return torch.tensor(date_data, dtype=torch.float32, device=device)

        inputs = {
                "text": tokenizer(list(set(text_data))).to(device),
                "vision": load_and_transform_images(image_path_data, preprocess_train),
                "location": load_and_transform_location_data(location_data, device),
                "date": load_and_transform_date_data(date_data, device)  # NEW
            }

        with torch.inference_mode():  # Faster inference mode

            # Compute features
            with torch.no_grad():
                image_features = model_clip.encode_image(inputs["vision"])
                text_features = model_clip.encode_text(inputs["text"])
                location_features = location_encoder(inputs["location"])
                date_features = inputs["date"]


            # Normalize features
            image_features /= image_features.norm(dim=-1, keepdim=True)
            text_features /= text_features.norm(dim=-1, keepdim=True)
            location_features /= location_features.norm(dim=-1, keepdim=True)
            date_features /= date_features.norm(dim=-1, keepdim=True)  # Normalize date features


            with torch.inference_mode():
                embeddings = {
                    "text": text_features,
                    "vision": image_features,
                    "location": location_features,
                    "date": date_features
                }

            return embeddings



    if load_model_name == "TaxaBind" or load_model_name == "ImageBind":

        # ✅ Instantiate TaxaBind model (without eval mode)
        config = PretrainedConfig.from_pretrained("MVRL/taxabind-config")
        model = TaxaBind(config)

        if load_model_name == "TaxaBind":
              # ✅ Get encoders (Apply eval mode only to encoders)
            image_text_encoder = model.get_image_text_encoder().to(device)
            image_text_encoder.eval()  
      
        else:
            checkpoint_path = "../../imagebind/imagebind_huge.pth"

            # Instantiate model (without downloading pretrained weights)
            _model = imagebind_model.imagebind_huge(pretrained=False)  # Set `pretrained=False`
            _model.to(device)

            # Load checkpoint
            checkpoint = torch.load(checkpoint_path, map_location=device)
            _model.load_state_dict(checkpoint)  # Load the saved weights

            #_model = _model.float()

            # Set model to evaluation mode
            _model.eval()

        location_encoder = model.get_location_encoder().to(device)
        location_encoder.eval() 

        def load_and_transform_location_data(location_data, device):
            return torch.tensor(location_data, dtype=torch.float32, device=device)

        if load_model_name == "TaxaBind":

            # ✅ Load data (adapted to match ImageBind style)
            def _load_and_transform_text(text_list, device):
                tokenizer = model.get_tokenizer()
                text_inputs = tokenizer(text_list)  # Tokenization
                return torch.tensor(text_inputs, device=device)  # Convert to tensor

            def _load_and_transform_vision_data(image_paths, device):
                image_processor = model.get_image_processor()
                images = [Image.open(img_path).convert("RGB") for img_path in image_paths]
                image_tensors = torch.stack([image_processor(image) for image in images])
                return image_tensors.to(device)
            
             # ✅ Process inputs
            inputs = {
                "text": _load_and_transform_text(list(set(text_data)), device),
                "vision": _load_and_transform_vision_data(image_path_data, device),
                "location": load_and_transform_location_data(location_data, device)
            }

            # ✅ Run inference (Use encoders, not model directly)
            with torch.inference_mode():
                embeddings = {
                    "text": image_text_encoder.encode_text(inputs["text"]),
                    "vision": image_text_encoder.encode_image(inputs["vision"]),
                    "location": location_encoder(inputs["location"])
                }
            return embeddings
        else:
            # Load data
            inputs = {
                "text": _data.load_and_transform_text(list(set(text_data)), device),
                "vision": _data.load_and_transform_vision_data(image_path_data, device)
            }
            _inputs = {"location": load_and_transform_location_data(location_data, device)}

            with torch.inference_mode():
                _embeddings = _model(inputs)
                text_embeddings = _embeddings["text"]
                vision_embeddings = _embeddings["vision"]

            # Define an upsampling layer
            location_proj = nn.Linear(512, 1024).to(device)

            # Run inference
            with torch.inference_mode():
                embeddings = {
                    "text": text_embeddings,
                    "vision": vision_embeddings,
                    "location": location_proj(location_encoder(_inputs["location"]))#location_encoder(_inputs["location"])
                }

            return embeddings
    
    else:

        # Load model
        if load_model_name == 'BioCLIP':
            model, preprocess_train, preprocess_val = open_clip.create_model_and_transforms(
                config_clip['model_name']
            )
            tokenizer = open_clip.get_tokenizer(config_clip['model_name'])
        elif "BioTroveCLIP" in load_model_name:
            # Load config and checkpoint
            with open(config_clip['config_path'], 'r') as f:
                open_clip_config = json.load(f)
            model, preprocess_train, preprocess_val = open_clip.create_model_and_transforms(
                config_clip['model_name'], pretrained=None
            )
            checkpoint = torch.load(config_clip['checkpoint_path'], map_location='cpu')
            state_dict = {
                k.replace('module.', ''): v for k, v in checkpoint['state_dict'].items()
            }
            model.load_state_dict(state_dict)
            tokenizer = open_clip.get_tokenizer(config_clip['model_name'])
        else:
            model, preprocess_train, preprocess_val = open_clip.create_model_and_transforms(
                config_clip['model_name'], pretrained=config_clip['pretrained']
            )
            tokenizer = open_clip.get_tokenizer(config_clip['model_name'])
        
        model.to(device)
        model.eval()


        # Load and preprocess images
        def load_and_transform_images(image_paths, preprocess_train):
            images = []
            
            for path in image_paths:
                try:
                    image = Image.open(path).convert("RGB")  # Ensure 3-channel RGB
                    image = preprocess_train(image)  # Apply CLIP transformations
                    images.append(image)
                except Exception as e:
                    print(f"Skipping {path}: {e}")  # Handle corrupted images

            # Stack into a batch tensor
            image_tensor = torch.stack(images).to(device)
            return image_tensor

        inputs = {
                "text": tokenizer(list(set(text_data))).to(device),
                "vision": load_and_transform_images(image_path_data, preprocess_train)
            }

        with torch.inference_mode():  # Faster inference mode
            #predict(model, preprocess_val, load_model_name)  # Call your functio
            
            #text_inputs = model.tokenize(text_descriptions).to(device)

            # Compute features
            with torch.no_grad():
                image_features = model.encode_image(inputs["vision"])
                text_features = model.encode_text(inputs["text"])

            # Normalize features
            image_features /= image_features.norm(dim=-1, keepdim=True)
            text_features /= text_features.norm(dim=-1, keepdim=True)

            with torch.inference_mode():
                embeddings = {
                    "text": text_features,
                    "vision": image_features,
                }

            return embeddings


# ================================
# Main loop
# ================================

def main(csv_file, json_file):
    models = {
        'CLIP': {'model_name': 'ViT-B-16', 'pretrained': 'openai', 'hf_hub': False},
        'MetaCLIP': {'model_name': 'ViT-B-32-quickgelu', 'pretrained': 'metaclip_400m'},
        'BioCLIP': {'model_name': 'hf-hub:imageomics/bioclip', 'pretrained': None, 'hf_hub': True},
        'BioTroveCLIP-BioCLIP': {
            'checkpoint_path': '../../clip/biotroveclip-vit-b-16-from-bioclip-epoch-8.pt',
            'config_path': '../../clip/open_clip_config.json',
            'model_name': 'ViT-B-16',
            'pretrained': None
        },
        'BioTroveCLIP-OpenAI': {
            'checkpoint_path': '../../clip/biotroveclip-vit-b-16-from-openai-epoch-40.pt',
            'config_path': '../../clip/open_clip_config.json',
            'model_name': 'ViT-B-16',
            'pretrained': None
        },
        'BioTroveCLIP-MetaCLIP': {
            'checkpoint_path': '../../clip/biotroveclip-vit-l-14-from-metaclip-epoch-12.pt',
            'config_path': '../../clip/open_clip_config.json',
            'model_name': 'ViT-L-14',
            'pretrained': None
        },
        'ImageBind': {},
        'TaxaBind': {},
        'MultimodalBio-BioCLIP': {
            'model_name': 'hf-hub:imageomics/bioclip',
            'pretrained': None,
            'hf_hub': True
        },
        'MultimodalBio-BioTrove-BioCLIP': {
            'checkpoint_path': '../clip/biotroveclip-vit-b-16-from-bioclip-epoch-8.pt',
            'config_path': '../clip/open_clip_config.json',
            'model_name': 'ViT-B-16',
            'pretrained': None
        }
    }

    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    torch.cuda.empty_cache()

    with open(json_file, "r") as file:
        data = json.load(file)

    for load_model_name, config_ in models.items():
        for plant, similar_species in data.items():
            sample_species = plant
            sample_similar_species = similar_species + [sample_species]

            text_data, image_path_data, location_data, date_data = load_data(
                csv_file=csv_file,
                similar_species=sample_similar_species
            )

            embeddings = load_model(load_model_name, config_, text_data, image_path_data, location_data, date_data, device)

            embeddings["vision"] = embeddings["vision"].to("cpu")
            embeddings["text"] = embeddings["text"].to("cpu")

            with torch.cuda.amp.autocast():
                similarity_scores = torch.softmax(
                    embeddings["vision"].to(device) @ embeddings["text"].to(device).T, dim=-1
                ).cpu().numpy()
            plot(similarity_scores, text_data, sample_species, load_model_name, "Dot", "(IxT)")

            with torch.cuda.amp.autocast():
                similarity_scores = torch.nn.functional.cosine_similarity(
                    embeddings["vision"].unsqueeze(1).to(device),
                    embeddings["text"].unsqueeze(0).to(device),
                    dim=-1
                ).cpu().numpy()
            plot(similarity_scores, text_data, sample_species, load_model_name, "Cosine", "(IxT)")

            del embeddings, similarity_scores
            torch.cuda.empty_cache()
            torch.cuda.ipc_collect()

# ================================
# Entry point with argparse
# ================================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run model evaluation on biodiversity dataset.")
    parser.add_argument(
        "csv_file",
        type=str,
        help="Path to the CSV file (e.g., plantae_Bellis_Leucanthemum_Matricaria_100.csv)"
    )
    parser.add_argument(
        "json_file",
        type=str,
        help="Path to the JSON file with similar species (e.g., similar_species_Bellis_Leucanthemum_Matricaria.json)"
    )
    args = parser.parse_args()
    main(args.csv_file, args.json_file)

    python new_benchmarks/inference.py new_benchmarks/CrypticBio-Benchmarks/CrypticBio-Common.csv


