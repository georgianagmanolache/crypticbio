#!/usr/bin/env python3
import argparse
import csv
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from urllib.request import urlopen, Request

DWCA_URL = "https://www.inaturalist.org/taxa/inaturalist-taxonomy.dwca.zip"

# ---------- helpers ----------

def fetch_zip(url: str) -> io.BytesIO:
    req = Request(url, headers={"User-Agent": "python/3"})
    with urlopen(req) as resp:
        data = resp.read()
    return io.BytesIO(data)

def _find_member(zf: zipfile.ZipFile, candidates):
    """Return first exact (case-insensitive) or endswith match from candidates."""
    namelist = zf.namelist()
    lower_map = {n.lower(): n for n in namelist}
    for cand in candidates:
        cl = cand.lower()
        if cl in lower_map:
            return lower_map[cl]
    # endswith fallback
    for name in namelist:
        for cand in candidates:
            if name.lower().endswith(cand.lower()):
                return name
    return None

def detect_col(header, *options):
    """Pick first option present (case-insensitive)."""
    hl = {h.lower(): h for h in header}
    for opt in options:
        if opt.lower() in hl:
            return hl[opt.lower()]
    return None

def is_latin_binomial(name: str) -> bool:
    parts = name.strip().split()
    if len(parts) != 2: return False
    g, s = parts
    return bool(re.fullmatch(r"[A-Z][a-z\-]+", g)) and bool(re.fullmatch(r"[a-z][a-z\-]*", s))

def list_vernacular_members(zf: zipfile.ZipFile):
    pat = re.compile(r"vernacular.*\.csv$", re.IGNORECASE)
    return sorted([n for n in zf.namelist() if pat.search(n)])

# ---------- core ----------

def build_mapping(dwca_url: str, vern_member_name: str, output_path: str, list_only: bool = False):
    buf = fetch_zip(dwca_url)
    with zipfile.ZipFile(buf) as zf:
        if list_only:
            for n in list_vernacular_members(zf):
                print(n)
            return

        taxa_member = _find_member(zf, ["taxa.csv", "Taxa.csv"])
        if not taxa_member:
            raise FileNotFoundError("taxa.csv not found in DWCA.")

        vern_member = _find_member(zf, [vern_member_name])
        if not vern_member:
            # be helpful: show options
            opts = "\n  - " + "\n  - ".join(list_vernacular_members(zf) or ["<none found>"])
            raise FileNotFoundError(
                f"'{vern_member_name}' not found in DWCA. Available vernacular CSVs:{opts}"
            )

        # Read taxa.csv
        with zf.open(taxa_member) as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
            header = next(reader)
            id_col = detect_col(header, "id", "taxonID")
            name_col = detect_col(header, "name", "scientificName", "canonicalName")
            rank_col = detect_col(header, "rank")
            if not id_col or not name_col:
                raise KeyError("taxa.csv missing id/taxonID or name/scientificName column.")
            i_id, i_name = header.index(id_col), header.index(name_col)
            i_rank = header.index(rank_col) if rank_col else None

            id_to_sci = {}
            for row in reader:
                if max(i_id, i_name) >= len(row): continue
                tid = row[i_id].strip(); sci = row[i_name].strip()
                if not tid or not sci: continue
                if is_latin_binomial(sci) or (i_rank is not None and row[i_rank].strip().lower() == "species"):
                    id_to_sci[tid] = sci

        # Read chosen vernacular CSV inside zip
        with zf.open(vern_member) as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
            header = next(reader)
            id_col = detect_col(header, "id", "taxonID")
            vn_col = detect_col(header, "vernacularName", "name")
            if not id_col or not vn_col:
                raise KeyError(f"{vern_member} missing id/taxonID or vernacularName/name column.")
            i_id_v, i_vn = header.index(id_col), header.index(vn_col)

            vern_by_id = defaultdict(set)
            for row in reader:
                if max(i_id_v, i_vn) >= len(row): continue
                tid = row[i_id_v].strip(); v = row[i_vn].strip()
                if tid and v:
                    vern_by_id[tid].add(v)

    # Join on id -> {scientific binomial: [vernaculars]}
    out = {sci: sorted(vern_by_id[tid])
           for tid, sci in id_to_sci.items()
           if tid in vern_by_id and vern_by_id[tid]}

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(f"Wrote {len(out):,} species to {output_path}")

# ---------- cli ----------

def main():
    ap = argparse.ArgumentParser(description="Make JSON: scientific (binomial) -> English vernaculars from iNat DWCA.")
    ap.add_argument("-u", "--url", default=DWCA_URL, help="DWCA zip URL")
    ap.add_argument("-m", "--member", default="VernacularNames-english.csv",
                    help="Exact (or suffix) name of vernacular CSV *inside* the zip (default: VernacularNames-english.csv)")
    ap.add_argument("-o", "--output", default="vernaculars_en_by_binomial.json",
                    help="Output JSON file")
    ap.add_argument("--list-vernaculars", action="store_true",
                    help="List vernacular CSVs inside the DWCA and exit")
    args = ap.parse_args()

    try:
        build_mapping(args.url, args.member, args.output, list_only=args.list_vernaculars)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
