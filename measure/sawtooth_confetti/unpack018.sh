#!/bin/sh
# Rebuild two experiment-018 captures from the paperholo-era evidence release (its tools/unpack.sh,
# the TIFF header from its headers/ folder, MANIFEST.tsv column 14), check each against the
# release's MANIFEST.tsv: the .jxl's sha256 (column 3) before, the rebuilt TIFF's (sha256_raw,
# column 8) after.  Scan 1 is the capture the record's footing A/B was run on (e018 sections
# 018.2 and 018.4, the manifest's record_ref); its second take is the same scraps scanned again.
set -eu
R="${PAPER_EVIDENCE_ROOT:?set PAPER_EVIDENCE_ROOT to the evidence archive root (measure/_evidence.py)}/paper-store-evidence-paperholo-era"
HERE="$(cd "$(dirname "$0")" && pwd)"
MAIN="$(dirname "$(git -C "$HERE" rev-parse --path-format=absolute --git-common-dir)")"
OUT="$MAIN/scratch/sawtooth-confetti/captures"
for name in confetti-canon-4800grey-1.tiff confetti-canon-4800grey-1-2ndtake.tiff; do
  path="018-confetti-c3-play/confetti/captures/$name.jxl"
  row=$(awk -F'\t' -v p="$path" '$1 == p' "$R/MANIFEST.tsv")
  jxl_sha=$(printf '%s' "$row" | cut -f3); raw_sha=$(printf '%s' "$row" | cut -f8)
  raw_bytes=$(printf '%s' "$row" | cut -f10); hdr=$(printf '%s' "$row" | cut -f14)
  echo "== $name jxl_sha=$jxl_sha raw_sha=$raw_sha raw_bytes=$raw_bytes hdr=$hdr"
  [ -e "$OUT/e018-$name" ] && { echo "exists, not overwritten: $OUT/e018-$name"; continue; }
  got=$(shasum -a 256 "$R/$path" | cut -d' ' -f1)
  [ "$got" = "$jxl_sha" ] || { echo "JXL MISMATCH $name $got"; continue; }
  sh "$R/tools/unpack.sh" "$R/$path" "$R/$hdr" "$raw_bytes" "$OUT/e018-$name"
  got=$(shasum -a 256 "$OUT/e018-$name" | cut -d' ' -f1)
  if [ "$got" = "$raw_sha" ]; then echo "OK e018-$name $got"
  else echo "RAW MISMATCH e018-$name $got"; mv "$OUT/e018-$name" "$OUT/e018-$name.MISMATCH"; fi
done
