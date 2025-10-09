# Similar Species Scraper

This project lets you **automatically scrape “Similar Species”** from [iNaturalist.org](https://www.inaturalist.org) for any list of scientific species names.  
It uses the official iNaturalist API to resolve the taxon ID and **Selenium** to parse the “Similar Species” tab., e.g., [Ranunculus repens](https://www.inaturalist.org/taxa/48229-Ranunculus-repens#similar-tab).
No manual driver installation required — it works with **Selenium Manager** and supports **Chrome**, **Edge**, **Firefox**, and **Safari**.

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
Donwload GBIF files from https://hosted-datasets.gbif.org/datasets/backbone/current/. 
```bash
wget -nc -P similar_species_webscraper/ https://hosted-datasets.gbif.org/datasets/backbone/current/backbone.zip
```
Extract GBIF Taxonomy species names in `gbif_species.txt` using `extract_taxa.py`:
```bash
python similar_species_webscraper/extract_taxa.py   
```

### Data extraction
An example is already avaiable with just 3 species similar_species_example.json:
```bash
python python gbif_download/gbif_download.py gbif_download/test.zip gbif_download/output.csv
```
