# CrypticBio: A Large Multimodal Dataset for Visually Confusing Species
We present [CrypticBio](https://huggingface.co/datasets/gmanolache/CrypticBio), the largest publicly available multimodal dataset of visually confusing species groups, specifically curated to support the development of AI models in the context of biodiversity identification applications. Visually confusing or cryptic species are groups of two or more taxa that are nearly indistinguishable based on visual characteristics alone. We open source-data the data pipeline, `CrypticBio-Curate`, which allows for custom subsets curation.


## Data Preprocessing
Before using this script, download the [metadata](https://huggingface.co/datasets/gmanolache/CrypticBio) from the Hugging Face repo.

This dataset can be recreated using:
1. [gbif_download](https://github.com/georgianagmanolache/crypticbio/tree/master/gbif_download) which contains step-by-step instruction to download metadata (i.e., `identifier` or link,`license`,`species` in scinetific binomial,`year`,`month`,`day`,`decimalLatitude`,`decimalLongitude`,`kingdom`,`phylum`,`class`,`order`,`family`,`genus`,`taxonRank` to filter non-species taxa) from GBIF DOIs.
2. [vernaculars_download](https://github.com/georgianagmanolache/crypticbio/tree/master/vernaculars_download) which contains step-by-step instruction to download language specific vernaculars. 
3. [similar_species_webscraper](https://github.com/georgianagmanolache/crypticbio/tree/master/similar_species_webscraper) which contains step-by step-instruction to download "Similar Species" from iNaturalist.

## Models

We evaluate state-of-the-art CLIP-style models trained on biodiversity data using the scientific and vernacular terminology of species. We use [BioCLIP](https://huggingface.co/imageomics/bioclip); [BioTrove-CLIP](https://huggingface.co/BGLab/BioTrove-CLIP)'s BioCLIP ViT-B-16 and OpenAI ViT-B-16 fine-tuned variants; and [TaxaBind](https://huggingface.co/MVRL/taxabind-vit-b-16) as image-only baseline models. For multimodal learning, we add embeddings obtained from the image encoders to those obtained from TaxaBind location and environmental features encoders, which are then used for zero-shot classification. We collect from [WorldClim-2.1](https://www.worldclim.org/data/worldclim21.html) environmental features for each observation based on the location metadata, which are then passed through TaxaBind's environmental encoder. We benchmark on all English available vernacular terminology, and we use species scientific term when the vernacular terminology is missing.

| Name | Model URL |
| --- | --- | 
| BioCLIP | [https://github.com/kim2429/AmazonParrots/tree/main/Images](https://huggingface.co/imageomics/bioclip) | 
| BioTrove-CLIP | [https://huggingface.co/BGLab/BioTrove-CLIP](https://huggingface.co/BGLab/BioTrove-CLIP) | 
| TaxaBind | [https://huggingface.co/MVRL/taxabind-vit-b-16](https://huggingface.co/MVRL/taxabind-vit-b-16) | 

## Existing Benchmarks

We report results on the following established benchmarks from prior scientific literature: [Amazon Parrots](https://github.com/kim2429/AmazonParrots/tree/main/Images), [Chiroptera Rhinolophidae Rhinolophus](https://zenodo.org/records/10613387), and [Squamata Lacertidae Podarcis](https://tinyurl.com/Podarcis-images). We also introduce four new benchmarks: CrytpitcBio-Common, CrypticBio-CommonUnseen, CrytpicBio-Endangered, and CrytpicBio-Invasive, avaiable in the [Hugging Face repo](https://huggingface.co/datasets/gmanolache/CrypticBio/tree/main).

Our package expects a valid path to each image to exist in its corresponding metadata file; therefore, metadata CSV paths must be updated before running each benchmark.

| Name | Original Source | Metadata | Images |
| --- | --- | --- | --- |
| Amazon Parrots | [https://github.com/kim2429/AmazonParrots/tree/main/Images](https://github.com/kim2429/AmazonParrots/tree/main/Images) | exisisting_benchmarks/AmazonParrots.csv |  |
| Chiroptera Rhinolophidae Rhinolophus | [https://zenodo.org/records/10613387](https://zenodo.org/records/10613387) | exisisting_benchmarks/ChiropteraRhinolophidaeRhinolophus.csv  |  |
| Squamata Lacertidae Podarcis | [https://tinyurl.com/ Podarcis-images](https://tinyurl.com/Podarcis-images) | exisisting_benchmarks/SquamataLacertidaePodarcis.csv |  |
| Bumble Bees | not publicly available | - | - |
| Confounding Species | not publicly available | - | - |
| Sea Turtles | not publicly available | - | - |

## New Benchmarks & Results
Our new benchmarks and reproducible experiment results are avaiable in [new_benchmarks](https://github.com/georgianagmanolache/crypticbio/tree/master/new_benchmarks).

## Similar Species Webscraper
Our reproducible similar species webscraper is avaiable in [similar_species_webscraper](https://github.com/georgianagmanolache/crypticbio/tree/master/similar_species_webscraper).


## Acknowledgments
Parts of this project page were adopted from the [Nerfies](https://nerfies.github.io/) page.

## License
<a rel="license" href="https://creativecommons.org/licenses/by-nc/4.0/">
  <img alt="Creative Commons License" style="border-width:0" src="https://i.creativecommons.org/l/by-nc/4.0/88x31.png" />
</a><br />
This work is licensed under a
<a rel="license" href="https://creativecommons.org/licenses/by-nc/4.0/">
  Creative Commons Attribution-NonCommercial 4.0 International License
</a>.

