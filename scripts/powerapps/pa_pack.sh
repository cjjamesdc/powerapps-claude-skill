#!/usr/bin/env bash
# Pack an unpacked source dir back into a .msapp.
# Usage: pa_pack.sh <src_dir> <path/to/output.msapp>
# Always pack to a NEW filename — never overwrite a prior build.
# The PA2001 checksum warning is benign (sources were edited).
set -e
SRC="${1:?usage: pa_pack.sh <src_dir> <output_msapp>}"
OUT="${2:?usage: pa_pack.sh <src_dir> <output_msapp>}"
if [ -f "$OUT" ]; then
  echo "ERROR: $OUT already exists. Use a new filename per the never-overwrite rule." >&2
  exit 1
fi
~/.dotnet/tools/pac canvas pack --sources "$SRC" --msapp "$OUT" 2>&1 | tail -3
echo "Packed → $OUT"
