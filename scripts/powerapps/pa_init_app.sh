#!/usr/bin/env bash
# Bootstrap a brand-new Power Apps Canvas app from the NZPP starter templates.
# Usage: pa_init_app.sh <AppName> <output.msapp>
#
# Generates: an App.fx.yaml with the green palette + session vars, a
# CanvasManifest.json at 640×1136, and a LoginScreen.fx.yaml stub.
# Packs to a new .msapp.
set -e
NAME="${1:?usage: pa_init_app.sh <AppName> <output.msapp>}"
OUT="${2:?usage: pa_init_app.sh <AppName> <output.msapp>}"
if [ -f "$OUT" ]; then
  echo "ERROR: $OUT already exists. Use a new filename." >&2
  exit 1
fi

TEMPLATES="$(dirname "$0")/templates"
WORK="/tmp/pa_init_$$"

mkdir -p "$WORK/Src" "$WORK/Other"
cp "$TEMPLATES/App.fx.yaml"        "$WORK/Src/"
cp "$TEMPLATES/CanvasManifest.json" "$WORK/"
"$(dirname "$0")/pa_scaffold_screen.py" LoginScreen ls > "$WORK/Src/LoginScreen.fx.yaml"

echo "Working dir: $WORK"
ls "$WORK/Src/"

~/.dotnet/tools/pac canvas pack --sources "$WORK" --msapp "$OUT" 2>&1 | tail -3
echo ""
echo "Created $NAME → $OUT"
echo "Next steps:"
echo "  1. Open the .msapp in Power Apps Studio (File → Browse)"
echo "  2. Wire SharePoint / Office 365 connections"
echo "  3. Scaffold more screens with pa_scaffold_screen.py"
