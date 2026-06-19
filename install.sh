#!/usr/bin/env bash
# Installs the Power Apps Canvas skill + toolchain into ~/.claude
# Safe to re-run. Backs up anything it would overwrite to <target>.bak-<timestamp>.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_HOME:-$HOME/.claude}"
TS="$(date +%Y%m%d-%H%M%S)"

backup() {  # $1 = path to back up if it exists
  if [ -e "$1" ] || [ -L "$1" ]; then
    mv "$1" "$1.bak-$TS"
    echo "  backed up existing $1 -> $1.bak-$TS"
  fi
}

echo "Installing Power Apps skill into $CLAUDE_DIR"
mkdir -p "$CLAUDE_DIR/commands" "$CLAUDE_DIR/scripts"

# 1. Slash command / skill
backup "$CLAUDE_DIR/commands/powerapps.md"
cp "$REPO_DIR/commands/powerapps.md" "$CLAUDE_DIR/commands/powerapps.md"
echo "  installed commands/powerapps.md"

# 2. Toolkit + 3. Build templates  (skill references these by absolute path)
for d in powerapps powerapps-build; do
  backup "$CLAUDE_DIR/scripts/$d"
  cp -R "$REPO_DIR/scripts/$d" "$CLAUDE_DIR/scripts/$d"
  echo "  installed scripts/$d"
done

# Make shell/python tools executable
chmod +x "$CLAUDE_DIR"/scripts/powerapps/*.sh "$CLAUDE_DIR"/scripts/powerapps/*.py 2>/dev/null || true

echo
echo "Done. Run /powerapps in Claude Code to use it."
echo "Note: the skill expects the 'pac' CLI (Power Platform CLI) on PATH —"
echo "see scripts/powerapps/pac_compatibility.md for install notes."
