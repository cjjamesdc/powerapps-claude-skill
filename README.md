# powerapps-claude-skill

Charles's full Power Apps Canvas skill for Claude Code, packaged for sharing across machines.

## What's inside

```
commands/powerapps.md        # the /powerapps slash command (the skill itself)
scripts/powerapps/           # inspection + edit + pack toolkit (pa_*.py/.sh, cheatsheets, design_tokens.md)
scripts/powerapps-build/     # control template library + reference build script
install.sh                   # copies the above into ~/.claude
```

The skill references the two `scripts/` dirs by absolute path (`~/.claude/scripts/powerapps/`
and `~/.claude/scripts/powerapps-build/`), so they must live there for it to work.

## Install

```bash
git clone https://github.com/cjjamesdc/powerapps-claude-skill.git
cd powerapps-claude-skill
./install.sh
```

`install.sh` is idempotent and backs up anything it would overwrite to `*.bak-<timestamp>`.
Set `CLAUDE_HOME` to install somewhere other than `~/.claude`.

Then run `/powerapps` in Claude Code.

## Requirements

- Claude Code
- Power Platform CLI (`pac`) on PATH — see `scripts/powerapps/pac_compatibility.md`
- Python 3 (for the `pa_*.py` toolkit scripts)

## Platform notes

Built and used on macOS (Apple Silicon). The `pac` CLI install path and a few shell
assumptions may differ on Linux — adapt `scripts/powerapps/pac_compatibility.md` and the
`pa_*.sh` helpers as needed.
