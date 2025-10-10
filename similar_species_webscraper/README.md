# Similar Species Scraper

This project lets you **automatically scrape “Similar Species”** from [iNaturalist.org](https://www.inaturalist.org) for any list of scientific species names.  
It uses the official iNaturalist API to resolve the taxon ID and **Selenium** to parse the “Similar Species” tab., e.g., [Ranunculus repens](https://www.inaturalist.org/taxa/48229-Ranunculus-repens#similar-tab).
No manual driver installation required — it works with **Selenium Manager** and supports **Chrome**, **Edge**, **Firefox**, and **Safari**.

Example `similar_species_example.json`:
```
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

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher  
- At least one browser installed: **Chrome**, **Microsoft Edge**, **Firefox**, or **Safari** (macOS).  
- (macOS + Safari) Enable **Develop → Allow Remote Automation** if using Safari.

> Selenium Manager will automatically handle drivers — no need for chromedriver or geckodriver.

---

## ⚙️ Setup
### Clone the repo and enter the tool folder
```bash
git clone https://github.com/georgianagmanolache/crypticbio.git
cd crypticbio/similar_species_webscraper
```

### Create a virtual environment 
maxcOS/Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
```
Windows (PowerShell)
```bash
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Prepare species list
Donwload GBIF taxonomy backbone.zip from https://hosted-datasets.gbif.org/datasets/backbone/current/. 
```bash
wget -nc -P similar_species_webscraper/ https://hosted-datasets.gbif.org/datasets/backbone/current/backbone.zip
```
Extract GBIF taxonomy species names in `gbif_species.txt` using `extract_taxa.py`:
```bash
python similar_species_webscraper/extract_taxa.py   
```

### Run the scraper
Extract similar species as dictionary in a `json` using `similar_species_webscraper.py`; you need to specify the input species file, e.g., `gbif_species.txt`, and the json output file, e.g., `similar_gbif_species.json`
```bash
python similar_species_webscraper/similar_species_webscraper.py similar_species_webscraper/gbif_species.txt similar_species_webscraper/similar_gbif_species.json
```
An example is already avaiable with just 3 species `similar_species_example.json`:
```bash
python similar_species_webscraper/similar_species_webscraper.py similar_species_webscraper/example/species_example.txt similar_species_webscraper/example/similar_species_example.json
```
`similar_species_example.json`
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
