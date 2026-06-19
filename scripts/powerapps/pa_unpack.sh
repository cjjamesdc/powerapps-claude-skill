#!/usr/bin/env bash
# Unpack a .msapp into editable YAML source.
# Usage: pa_unpack.sh <path/to/file.msapp> [out_dir]
# If out_dir omitted, defaults to /tmp/pa_unpack/<basename>
set -e
MSAPP="${1:?usage: pa_unpack.sh <msapp> [out_dir]}"
OUT="${2:-/tmp/pa_unpack/$(basename "$MSAPP" .msapp)}"
rm -rf "$OUT"
mkdir -p "$OUT"
~/.dotnet/tools/pac canvas unpack --msapp "$MSAPP" --sources "$OUT" 2>&1 | tail -3
echo "Unpacked → $OUT"
echo "Source: $OUT/Src/"
