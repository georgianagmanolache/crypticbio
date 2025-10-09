# Similar Species Scraper

This project lets you **automatically scrape “Similar Species”** from [iNaturalist.org](https://www.inaturalist.org) for any list of scientific species names.  
It uses the official iNaturalist API to resolve the taxon ID and **Selenium** to parse the “Similar” tab.   
No manual driver installation required — it works with **Selenium Manager** and supports **Chrome**, **Edge**, **Firefox**, and **Safari**.

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher  
- At least one browser installed: **Chrome**, **Microsoft Edge**, **Firefox**, or **Safari** (macOS).  
- (macOS + Safari) Enable **Develop → Allow Remote Automation** if using Safari.

> 🧠 Selenium Manager will automatically handle drivers — no need for chromedriver or geckodriver.

---

## ⚙️ Setup

```bash
# Create and enter project directory
mkdir inat-similar-scraper
cd inat-similar-scraper

# Create a virtual environment (recommended)
python3 -m venv .venv
# Activate
source .venv/bin/activate       # macOS/Linux
# .venv\Scripts\Activate.ps1    # Windows PowerShell

# Create requirements file
cat > requirements.txt << 'EOF'
selenium>=4.6.0
requests>=2.31.0
beautifulsoup4>=4.12.2
lxml>=4.9.3
EOF

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

## 📝 Changing the Species List
Donwload GBIF Taxonomy
```bash
wget -nc -P similar_species_webscraper/ https://hosted-datasets.gbif.org/datasets/backbone/current/backbone.zip
```
Extract GBIF Taxonomy species names in gbif_species.txt:
```bash
python similar_species_webscraper/extract_taxa.py   
```
Extract similar species as list of dicttionary in a .json; 
```bash
python similar_species_webscraper/similar_species_webscraper.py similar_species_webscraper/gbif_species.txt similar_species_webscraper/similar_gbif_species.json
```

An example is already avaiable with just 3 species similar_species_example.json:
```bash
python similar_species_webscraper/similar_species_webscraper.py similar_species_webscraper/species_example.txt similar_species_webscraper/similar_species_example.json
```
similar_species_example.json
```bash
{
    "Ranunculus repens": [
        "Ranunculus acris",
        "Ranunculus bulbosus",
        "Ranunculus hispidus",
        "Ranunculus lanuginosus",
        "Ranunculus occidentalis",
        "Ranunculus sardous",
        "Ranunculus polyanthemos",
        "Ranunculus orthorhynchus",
        "Ficaria verna",
        "Ranunculus auricomus",
        "Ranunculus multifidus",
        "Potentilla reptans",
        "Caltha palustris",
        "Chelidonium majus",
        "Petroselinum crispum",
        "Argentina anserina",
        "Ranunculus sceleratus",
        "Anemonoides ranunculoides",
        "Artemisia vulgaris",
        "Ranunculus uncinatus",
        "Ranunculus lappaceus",
        "Ranunculus californicus",
        "Geum urbanum",
        "Potentilla indica"
    ],
    "Ficaria verna": [
        "Caltha palustris",
        "Glechoma hederacea",
        "Gagea lutea",
        "Centella asiatica",
        "Lysimachia nummularia",
        "Eranthis hyemalis",
        "Anemonoides ranunculoides",
        "Ranunculus repens",
        "Asarum europaeum",
        "Alliaria petiolata",
        "Ranunculus fascicularis",
        "Hydrocotyle americana",
        "Ranunculus abortivus",
        "Chelidonium majus",
        "Ranunculus californicus",
        "Packera aurea",
        "Ranunculus bulbosus",
        "Dichondra carolinensis",
        "Claytonia perfoliata",
        "Hydrocotyle ranunculoides",
        "Tussilago farfara",
        "Ranunculus bullatus",
        "Chrysosplenium alternifolium",
        "Dichondra repens"
    ],
    "Caltha palustris": [
        "Ficaria verna",
        "Ranunculus repens",
        "Caltha leptosepala",
        "Lysimachia nummularia",
        "Chelidonium majus",
        "Anemonoides ranunculoides",
        "Ranunculus cassubicus",
        "Caltha chionophila",
        "Ranunculus hispidus",
        "Calla palustris",
        "Eranthis hyemalis",
        "Chelidonium diphyllum",
        "Asarum canadense",
        "Caltha natans",
        "Argentina anserina",
        "Ranunculus abortivus",
        "Packera aurea",
        "Hydrocotyle ranunculoides",
        "Tussilago farfara",
        "Caltha biflora",
        "Alliaria petiolata"
    ]
}
```
