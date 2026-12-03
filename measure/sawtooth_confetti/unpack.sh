#!/bin/sh
# Rebuild three sheet-J captures from the evidence release (its tools/unpack.sh), check each against
# the release's MANIFEST.tsv: the .jxl's sha256 (column 3) before, the rebuilt TIFF's (sha256_raw,
# column 8) after.
set -eu
R="${PAPER_EVIDENCE_ROOT:?set PAPER_EVIDENCE_ROOT to the evidence archive root (measure/_evidence.py)}/paper-store-evidence-holo-2026-10"
HERE="$(cd "$(dirname "$0")" && pwd)"
MAIN="$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")"
OUT="$MAIN/scratch/sawtooth-confetti/captures"
for rel in J-copy1-confetti/captures/J-confetti-canon-2400rgb-6a.tiff.jxl \
           J-copy1-confetti/captures/J-confetti-canon-2400rgb-3a.tiff.jxl \
           J-copy2-whole/captures/J-whole-canon-2400rgb-a.tiff.jxl; do
  path="035-sheet-j-confetti/$rel"
  row=$(awk -F'\t' -v p="$path" '$1 == p' "$R/MANIFEST.tsv")
  jxl_sha=$(printf '%s' "$row" | cut -f3); raw_sha=$(printf '%s' "$row" | cut -f8)
  raw_bytes=$(printf '%s' "$row" | cut -f10); hdr=$(printf '%s' "$row" | cut -f14)
  name=$(basename "$rel" .jxl)
  echo "== $name jxl_sha=$jxl_sha raw_sha=$raw_sha raw_bytes=$raw_bytes hdr=$hdr"
  got=$(shasum -a 256 "$R/$path" | cut -d' ' -f1)
  [ "$got" = "$jxl_sha" ] || { echo "JXL MISMATCH $name $got"; continue; }
  sh "$R/tools/unpack.sh" "$R/$path" "$R/$hdr" "$raw_bytes" "$OUT/$name"
  got=$(shasum -a 256 "$OUT/$name" | cut -d' ' -f1)
  if [ "$got" = "$raw_sha" ]; then echo "OK $name $got"; else echo "RAW MISMATCH $name $got"; mv "$OUT/$name" "$OUT/$name.MISMATCH"; fi
done
