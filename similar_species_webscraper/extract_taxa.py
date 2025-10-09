import zipfile
import pandas as pd

# 📥 Path to the GBIF backbone.zip file (download manually or script can use this)
ZIP_FILE = "similar_species_webscraper/backbone.zip"  # or a full path if needed
OUTPUT_FILE = "similar_species_webscraper/gbif_species.txt"


# Name of the file inside the zip
TAXON_FILE = "Taxon.tsv"

print(f"📂 Opening {ZIP_FILE} ...")
with zipfile.ZipFile(ZIP_FILE, "r") as z:
    with z.open(TAXON_FILE) as f:
        # read only needed columns for speed
        usecols = ["canonicalName"]
        usecols.append("taxonRank")

        print(f"📖 Reading {TAXON_FILE} from ZIP...")
        df = pd.read_csv(f, sep="\t", usecols=usecols, dtype=str, low_memory=False)

# 🧹 Filter for species if required
df = df[df["taxonRank"] == "species"]

# 🧼 Clean names (drop NA + duplicates)
names = df["canonicalName"].dropna().drop_duplicates()

# 💾 Save to file
names.to_csv(OUTPUT_FILE, index=False, header=False)

print(f"✅ Extracted {len(names):,} scientific names to {OUTPUT_FILE}")
