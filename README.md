# powerapps-claude-skill

CJ's full Power Apps Canvas skill for Claude Code, packaged for sharing across
machines. Modern skill format: a compact router (`SKILL.md`) that auto-triggers
on Power Apps work, with the deep material split into reference files that load
only when needed.

## What's inside

```
skills/powerapps/SKILL.md      # the router — quick start, iron rules, tool index
skills/powerapps/references/   # process, yaml-rules, build-workflows,
                               #   sharepoint-powerfx, debugging, machine-notes
scripts/powerapps/             # inspection + edit + pack toolkit (pa_*.py/.sh, cheatsheets, design_tokens.md)
scripts/powerapps-build/       # control template library + reference build script
install.sh                     # copies the above into ~/.claude
```

The skill references the two `scripts/` dirs by absolute path
(`~/.claude/scripts/powerapps/` and `~/.claude/scripts/powerapps-build/`),
so they must live there for it to work.

## Install

```bash
git clone https://github.com/cjjamesdc/powerapps-claude-skill.git
cd powerapps-claude-skill
./install.sh
```

`install.sh` is idempotent (keeps at most one `.bak` per target) and retires
the legacy `~/.claude/commands/powerapps.md` from older versions. Set
`CLAUDE_HOME` to install somewhere other than `~/.claude`.

After install the skill loads automatically whenever Power Apps work comes up
in Claude Code (mentions of Canvas apps, .msapp, Power Fx, pac, SharePoint
apps, NZPP). You can also invoke it explicitly with `/powerapps`.

## Requirements

- Claude Code
- Power Platform CLI (`pac` 1.29.11, pinned) — per-machine install notes in
  `skills/powerapps/references/machine-notes.md`
- Python 3 (for the `pa_*.py` toolkit scripts)

## Platform notes

Primary Power Apps machine is the MacBook (Apple Silicon). Machine-specific
pac/.NET paths for the MacBook and the CachyOS Linux PC are documented in
`skills/powerapps/references/machine-notes.md` — the skill itself is portable.
