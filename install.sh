#!/usr/bin/env bash
# Installs the Power Apps Canvas skill + toolchain into ~/.claude
# Idempotent: keeps at most ONE backup per target (<target>.bak), replacing
# any previous backup, so re-runs don't accumulate copies.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_HOME:-$HOME/.claude}"

backup() {  # $1 = path to back up if it exists (replaces any prior .bak)
  if [ -e "$1" ] || [ -L "$1" ]; then
    rm -rf "$1.bak"
    mv "$1" "$1.bak"
    echo "  backed up existing $1 -> $1.bak"
  fi
}

echo "Installing Power Apps skill into $CLAUDE_DIR"
mkdir -p "$CLAUDE_DIR/skills" "$CLAUDE_DIR/scripts"

# 1. Skill (modern format: skills/powerapps/SKILL.md + references/)
backup "$CLAUDE_DIR/skills/powerapps"
cp -R "$REPO_DIR/skills/powerapps" "$CLAUDE_DIR/skills/powerapps"
echo "  installed skills/powerapps (SKILL.md + references/)"

# Retire the legacy slash-command file if a previous version installed it
if [ -e "$CLAUDE_DIR/commands/powerapps.md" ]; then
  backup "$CLAUDE_DIR/commands/powerapps.md"
  echo "  retired legacy commands/powerapps.md (superseded by the skill)"
fi

# 2. Toolkit + 3. Build templates (the skill references these by absolute path)
for d in powerapps powerapps-build; do
  backup "$CLAUDE_DIR/scripts/$d"
  cp -R "$REPO_DIR/scripts/$d" "$CLAUDE_DIR/scripts/$d"
  echo "  installed scripts/$d"
done

# Make shell/python tools executable
chmod +x "$CLAUDE_DIR"/scripts/powerapps/*.sh "$CLAUDE_DIR"/scripts/powerapps/*.py 2>/dev/null || true

echo
echo "Done. The 'powerapps' skill now loads automatically when Power Apps work"
echo "comes up (or invoke it explicitly with /powerapps)."
echo "Note: the skill expects the 'pac' CLI — see"
echo "$CLAUDE_DIR/skills/powerapps/references/machine-notes.md for per-machine setup."
