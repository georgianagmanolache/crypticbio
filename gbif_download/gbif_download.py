import csv
import os
import sys
import sqlite3
import zipfile
from contextlib import closing
from typing import Optional

REQUIRED_OUT_COLS = [
    "identifier",           # from multimedia
    "license",              # from multimedia (or 'licence')
    "species",
    "year",
    "month",
    "day",
    "decimalLatitude",
    "decimalLongitude",
    "kingdom",
    "phylum",
    "class",
    "order",
    "family",
    "genus",
    "taxonRank",
]

# --- helpers ---

def find_member(z: zipfile.ZipFile, *candidates) -> Optional[str]:
    names = {n.lower(): n for n in z.namelist()}
    for c in candidates:
        if c.lower() in names:
            return names[c.lower()]
    return None

def is_empty(v: Optional[str]) -> bool:
    if v is None:
        return True
    s = str(v).strip()
    if not s:
        return True
    # Treat common empties as nulls too
    if s in {"\\N", "NA", "NaN", "null", "NULL"}:
        return True
    return False

def read_tsv_dicts(z: zipfile.ZipFile, member: str):
    with z.open(member, "r") as f:
        # decode per line; GBIF uses UTF-8
        gen = (line.decode("utf-8", "replace") for line in f)
        reader = csv.DictReader(gen, delimiter="\t")
        for row in reader:
            yield row

# --- pipeline ---

def build_occ_map(db: sqlite3.Connection, z: zipfile.ZipFile, occ_member: str):
    """Create occ_map(occurrenceID PRIMARY KEY, gbifID) for mapping in multimedia pass."""
    db.execute("DROP TABLE IF EXISTS occ_map")
    db.execute("CREATE TABLE occ_map (occurrenceID TEXT PRIMARY KEY, gbifID TEXT)")
    db.execute("PRAGMA synchronous=OFF")
    db.execute("PRAGMA journal_mode=MEMORY")

    batch = []
    for row in read_tsv_dicts(z, occ_member):
        occid = (row.get("occurrenceID") or "").strip()
        gbif  = (row.get("gbifID") or "").strip()
        if occid and gbif:
            batch.append((occid, gbif))
            if len(batch) >= 50_000:
                db.executemany("INSERT OR IGNORE INTO occ_map(occurrenceID, gbifID) VALUES (?,?)", batch)
                batch.clear()
    if batch:
        db.executemany("INSERT OR IGNORE INTO occ_map(occurrenceID, gbifID) VALUES (?,?)", batch)

    db.execute("CREATE INDEX IF NOT EXISTS idx_occ_map_occ ON occ_map(occurrenceID)")
    db.commit()

def build_multimedia_by_gbif(db: sqlite3.Connection, z: zipfile.ZipFile, mm_member: str):
    """
    Create mm(gbifID PRIMARY KEY, identifier, license).
    Try to resolve gbifID from multimedia.gbifID, else from occurrenceID/coreid via occ_map.
    Keep the first non-empty identifier/license per gbifID.
    """
    db.execute("DROP TABLE IF EXISTS mm")
    db.execute("CREATE TABLE mm (gbifID TEXT PRIMARY KEY, identifier TEXT, license TEXT)")
    db.execute("PRAGMA synchronous=OFF")
    db.execute("PRAGMA journal_mode=MEMORY")

    # figure out which license spelling exists
    # read header quickly
    with z.open(mm_member, "r") as f:
        head = f.readline().decode("utf-8", "replace")
        cols = [c.strip() for c in head.strip().split("\t")]
    lic_col = "license" if "license" in cols else ("licence" if "licence" in cols else None)

    cur = db.cursor()
    sel_occ = db.cursor()

    for row in read_tsv_dicts(z, mm_member):
        gbif = (row.get("gbifID") or "").strip()

        if not gbif:
            # try via occurrenceID or coreid using occ_map
            occid = (row.get("occurrenceID") or "").strip()
            if not occid:
                occid = (row.get("coreid") or "").strip()
            if occid:
                sel_occ.execute("SELECT gbifID FROM occ_map WHERE occurrenceID = ?", (occid,))
                r = sel_occ.fetchone()
                gbif = r[0] if r and r[0] else ""

        if not gbif:
            continue  # can't join this multimedia row

        identifier = (row.get("identifier") or "").strip()
        license_v = (row.get(lic_col) or "").strip() if lic_col else ""

        # upsert: keep first non-empty values
        cur.execute("SELECT identifier, license FROM mm WHERE gbifID = ?", (gbif,))
        existing = cur.fetchone()
        if existing:
            cur_id, cur_lic = existing
            new_id = cur_id if cur_id else identifier
            new_lic = cur_lic if cur_lic else license_v
            if new_id != cur_id or new_lic != cur_lic:
                cur.execute("UPDATE mm SET identifier = ?, license = ? WHERE gbifID = ?", (new_id, new_lic, gbif))
        else:
            cur.execute("INSERT OR IGNORE INTO mm(gbifID, identifier, license) VALUES (?,?,?)", (gbif, identifier, license_v))

    db.execute("CREATE INDEX IF NOT EXISTS idx_mm_gbif ON mm(gbifID)")
    db.commit()

def write_joined(z: zipfile.ZipFile, occ_member: str, db: sqlite3.Connection, out_csv_path: str):
    os.makedirs(os.path.dirname(out_csv_path) or ".", exist_ok=True)
    wrote_header = False

    with open(out_csv_path, "w", encoding="utf-8", newline="") as outf, closing(db.cursor()) as cur:
        writer = csv.writer(outf)
        for row in read_tsv_dicts(z, occ_member):
            gbif = (row.get("gbifID") or "").strip()
            if not gbif:
                continue

            cur.execute("SELECT identifier, license FROM mm WHERE gbifID = ?", (gbif,))
            mm = cur.fetchone()
            if not mm:
                continue  # only keep occurrences that have multimedia

            out_row = {
                "identifier": mm[0] or "",
                "license":   mm[1] or "",
                "species":   (row.get("species") or "").strip(),
                "year":      (row.get("year") or "").strip(),
                "month":     (row.get("month") or "").strip(),
                "day":       (row.get("day") or "").strip(),
                "decimalLatitude":  (row.get("decimalLatitude") or "").strip(),
                "decimalLongitude": (row.get("decimalLongitude") or "").strip(),
                "kingdom":   (row.get("kingdom") or "").strip(),
                "phylum":    (row.get("phylum") or "").strip(),
                "class":     (row.get("class") or "").strip(),
                "order":     (row.get("order") or "").strip(),
                "family":    (row.get("family") or "").strip(),
                "genus":     (row.get("genus") or "").strip(),
                "taxonRank": (row.get("taxonRank") or "").strip(),
            }

            # drop rows where ANY required field is empty/null
            # Define exceptions: (class_name, field_that_can_be_empty)
            EXCEPTIONS = [
                ("Squamata", "order"),
            ]

            def is_exception(row):
                for class_name, field in EXCEPTIONS:
                    if row.get("class") == class_name and is_empty(row.get(field)):
                        return True
                return False

            # drop rows unless exception applies
            if any(is_empty(out_row[c]) for c in REQUIRED_OUT_COLS):
                if not is_exception(out_row):
                    continue

            if not wrote_header:
                writer.writerow(REQUIRED_OUT_COLS)
                wrote_header = True

            writer.writerow([out_row[c] for c in REQUIRED_OUT_COLS])

def main():
    if len(sys.argv) < 3:
        print("Usage: python gbif_download.py <gbif_download.zip> <out.csv>")
        sys.exit(1)

    zip_path = sys.argv[1]
    out_csv = sys.argv[2]
    if not os.path.exists(zip_path):
        print(f"❌ ZIP not found: {zip_path}")
        sys.exit(1)

    with zipfile.ZipFile(zip_path, "r") as z, sqlite3.connect(":memory:") as db:
        # Use an on-disk DB instead if memory-constrained:
        # db = sqlite3.connect("gbif_join_temp.sqlite")

        occ_member = find_member(z, "occurrence.txt", "occurrence.csv")
        mm_member  = find_member(z, "multimedia.txt", "multimedia.csv")
        if not occ_member or not mm_member:
            print("❌ Could not find occurrence.txt and/or multimedia.txt in the ZIP")
            sys.exit(1)

        print("📚 Building occurrenceID → gbifID map …")
        build_occ_map(db, z, occ_member)

        print("🖼️  Building multimedia (by gbifID) …")
        build_multimedia_by_gbif(db, z, mm_member)

        print("🔗 Writing joined CSV (occurrence WITH multimedia) …")
        write_joined(z, occ_member, db, out_csv)

        print(f"✅ Done. Wrote: {out_csv}")

if __name__ == "__main__":
    main()
