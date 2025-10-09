#!/usr/bin/env bash
set -euo pipefail

DEST="DOIs"
mkdir -p "$DEST"

# ---- put your 10 DOIs here ----
DOIS=(
  "https://doi.org/10.15468/dl.7sagsw"
  "https://doi.org/10.15468/dl.ezf88w"
  "https://doi.org/10.15468/dl.umgadx"
  "https://doi.org/10.15468/dl.6vb583"
  "https://doi.org/10.15468/dl.z7fgt2"
  "https://doi.org/10.15468/dl.mbmsmm"
  "https://doi.org/10.15468/dl.eg3pv4"
  "https://doi.org/10.15468/dl.59pyzp"
  "https://doi.org/10.15468/dl.pz84ny"
  "https://doi.org/10.15468/dl.kjmm6s"
)

resolve_zip_url () {
  local doi="$1"
  # Follow redirects and extract first .zip URL on the landing page
  curl -sSL "$doi" | grep -Eo 'https?://[^"]+\.zip' | head -n1
}

for doi in "${DOIS[@]}"; do
  echo "➡️  Resolving $doi"
  zip_url="$(resolve_zip_url "$doi")" || zip_url=""
  if [[ -z "$zip_url" ]]; then
    echo "   ❌ No .zip link found on landing page (maybe needs login?): $doi"
    continue
  fi
  echo "   ⬇️  $zip_url"
  wget -nc --content-disposition -P "$DEST" "$zip_url"
done

echo "✅ All done. Files in: $DEST/"
