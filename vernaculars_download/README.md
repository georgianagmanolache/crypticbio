# iNaturlaist Vernaculars Downloader

This project lets you **download scpeises data** from [iNaturlaist](https://www.inaturlaist.org).
The vernaculars are downloaded as json from iNaturalist taxonomy https://www.inaturalist.org/taxa/inaturalist-taxonomy.dwca.zip.

Example `vernaculars_english.json`:
```
{
  "Aramus guarauna": [
    "Limpkin",
    "Scolopaceous Courlan",
    "courlan"
  ],
  "Cariama cristata": [
    "Crested Cariama",
    "Red-legged Seriema"
  ],
  "Chunga burmeisteri": [
    "Black-legged Seriema"
  ],
  ...
}
```

> Notes:
> - This script downloads vernaculars per specified language as dictonaries in jsons.
> - Default language is English avaiable in the zip as `VernacularNames-english.csv`.
> - List possible vernacular CSVs inside the zip bash `python vernaculars_download.py --list-vernaculars`

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher  

---

## ⚙️ Setup
### Clone the repo and enter the tool folder
```bash
git clone https://github.com/georgianagmanolache/crypticbio.git
cd crypticbio/vernaculars_download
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

### Data extraction
Each file must be downloaded with `vernculars_download.py`. The repo contains English vernaculars `vernaculars.json` generated with:
```bash
python vernaculars_download.py --output vernaculars_english.json
```
Generate other lanuages vernacular names, e.g., French `VernacularNames-french.csv`, or Spanish `VernacularNames-spanish.csv`:
```bash
python vernaculars_download.py --member VernacularNames-french.csv --output vernaculars_french.json
```
List possible vernacular CSVs:
```bash
python make_inat_vernaculars.py --list-vernaculars
```
