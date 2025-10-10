# GBIF Species Downloader

This project lets you **download scpeises data** from [GBIF](https://www.gbif.org).
It uses the data format available in GBIF:
- **Container:** ZIP archive (Darwin Core Archive, **DwC-A**)
- **Character encoding:** UTF-8
- **Line endings:** LF (`\n`)
- **Delimiter:** Tab (`\t`) in text tables
- **Header row:** Present (first line = column names)
- **Null / missing values:** Usually empty string; sometimes `\N` (treat both as null)
- **Quoting/escaping:** None (plain TSV)

Typical files inside the ZIP:

- `occurrence.txt`  
  Tab-delimited table with one row per occurrence record (core file).

- `multimedia.txt` *(optional)*  
  Tab-delimited table of related media (images, audio, etc.); joined to the core via `coreid`, `occurrenceID`, or `gbifID`.

- `verbatim.txt` *(optional)*  
  Raw, un-interpreted source fields.

- `reference.txt` *(optional)*  
  Additional Darwin Core extensions.

- `meta.xml`  
  Mapping file describing how each text file’s columns map to Darwin Core terms (schema for the archive).

- `eml.xml` 
  Dataset metadata in EML format (title, creators, license, citation, etc.).

- `citation.txt` *(optional)*  
  Plain-text citation to use for the download.

- `README.html` *(optional)*  
  Human-readable info about the download.

> Notes:
> - Some exports may include `occurrence.csv` instead of `.txt`, but content is still tab-delimited.
> - This script uses mainly `occurrence` and  `multimedia` files.


---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher  

---

## ⚙️ Setup
### Clone the repo and enter the tool folder
```bash
git clone https://github.com/georgianagmanolache/crypticbio.git
cd crypticbio/gbif_download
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

### Prepare species list
The CrypticBio list of GBIF download DOIs:
- https://doi.org/10.15468/dl.7sagsw
- https://doi.org/10.15468/dl.ezf88w
- https://doi.org/10.15468/dl.umgadx
- https://doi.org/10.15468/dl.6vb583
- https://doi.org/10.15468/dl.z7fgt2
- https://doi.org/10.15468/dl.mbmsmm
- https://doi.org/10.15468/dl.eg3pv4
- https://doi.org/10.15468/dl.59pyzp
- https://doi.org/10.15468/dl.pz84ny
- https://doi.org/10.15468/dl.kjmm6s

You will be redirected to the GBIF download landing page for that specific result.
Click Download to get the ZIP (it includes occurrence.txt, meta.xml, citations.txt, etc.).

### Data extraction
Each file must be downloaded with `gbif_download.py`:
```bash
python python gbif_download.py <input.zip> <output.csv>
```
The repo contains an example file `output.csv` generated from GBIF input `test.zip`:
```bash
python python gbif_download/gbif_download.py gbif_download/test.zip gbif_download/output.csv
```
