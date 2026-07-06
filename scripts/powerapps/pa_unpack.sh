#!/usr/bin/env bash
# Unpack a .msapp into editable YAML source.
# Usage: pa_unpack.sh <path/to/file.msapp> [out_dir]
# If out_dir omitted, defaults to /tmp/pa_unpack/<basename>
set -e
MSAPP="${1:?usage: pa_unpack.sh <msapp> [out_dir]}"
OUT="${2:-/tmp/pa_unpack/$(basename "$MSAPP" .msapp)}"

# Refuse to clobber a directory that isn't a previous unpack: only wipe OUT
# if it's empty or clearly contains pac canvas sources.
if [ -d "$OUT" ] && [ -n "$(ls -A "$OUT" 2>/dev/null)" ]; then
  if [ ! -d "$OUT/Src" ] && [ ! -f "$OUT/CanvasManifest.json" ]; then
    echo "ERROR: $OUT exists, is not empty, and doesn't look like an unpack dir." >&2
    echo "       Refusing to delete it. Pass an empty/new out_dir." >&2
    exit 1
  fi
fi
rm -rf "$OUT"
mkdir -p "$OUT"
~/.dotnet/tools/pac canvas unpack --msapp "$MSAPP" --sources "$OUT" 2>&1 | tail -3
echo "Unpacked → $OUT"
echo "Source: $OUT/Src/"
