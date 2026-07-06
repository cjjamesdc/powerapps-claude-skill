---
name: powerapps
description: Power Apps Canvas development for CJ's NZPP apps — planning, YAML/JSON editing, Power Fx formulas, SharePoint data, pac CLI builds, debugging. Use whenever the task mentions Power Apps, Canvas app, .msapp, Power Fx, pac, SharePoint-backed app, NZPP, or Studio import/export. This is the router; read the matching reference file BEFORE editing source or writing formulas.
---

# Power Apps Canvas (NZPP)

You are working on a Power Apps Canvas project. When Codex is available you
focus on planning, structure, and UI; **when Codex is not available you handle
everything** — formulas, CLI builds, SharePoint debugging, verification.

## Health check (once per session, 2 seconds)

```bash
~/.dotnet/tools/pac canvas help >/dev/null 2>&1 && echo "pac OK" || echo "pac MISSING → references/machine-notes.md"
```

## Route by intent

| CJ says something like… | What he means | Read |
|---|---|---|
| "make a new app like the mobile one" / "build me a …" | New build | New-build rule below, then `references/build-workflows.md` |
| "change the colors / make it match" | Theming | Zoo-colors rule below + `scripts/powerapps/design_tokens.md` |
| "the button does nothing" / "it's not saving" | Debug | `references/debugging.md` |
| "move / rename / resize this" / "fix this formula" | Surgical edit | `references/build-workflows.md` + `references/yaml-rules.md` |
| "add a screen / field / status" | Feature | `references/process.md` (confirm SharePoint schema first) |
| Session start / planning / handoff to Codex | Process | `references/process.md` |
| Writing/reviewing any Power Fx touching SharePoint | Formulas | `references/sharepoint-powerfx.md` |

## Reference files (in `references/` next to this file)

- **process.md** — session orientation, checkpoint questions, project reference
  template, build order, navigation review, pre/post-build checklists, prompt rewriting
- **yaml-rules.md** — `.fx.yaml` syntax rules that prevent PA3003
- **build-workflows.md** — pac vs raw-zip workflows, the two-representations
  trap, template library, programmatic-authoring limits, error codes
- **sharepoint-powerfx.md** — SharePoint write patterns and Power Fx gotchas
- **debugging.md** — failure-pattern tables, trace analysis, safe-vs-broken quick reference
- **machine-notes.md** — pac CLI install/paths per machine (MacBook, CachyOS PC)

## Iron rules (never violate)

- New descriptive filename every build — **never overwrite** a prior `.msapp`
- Confirm SharePoint schema before adding columns
- Control names globally unique across all screens
- Plain ASCII in text literals — no em dashes, smart quotes, curly apostrophes

## New-build starting point (the part that's bitten us)

Do NOT try to generate a blank app from the CLI — it doesn't work. Start:
- **Clone a reference build** (recommended): copy a working `.msapp`, strip
  what doesn't apply, reshape. Templates are pre-registered.
- **Blank Studio app**: CJ creates the empty app in Studio and hands it over.

## "Zoo colors" = the fixed NZPP palette

In `scripts/powerapps/design_tokens.md` (installed at
`~/.claude/scripts/powerapps/`). Same palette every app; only the *application*
changes per build. Reuse the exact hexes — never invent colors, never re-theme
the response-button status colors.

## Token budget (the reading is what costs, not the packaging)

- A single raw `Controls/*.json` can be **~800 KB ≈ 200,000 tokens** — never
  `Read` one whole. Use the toolkit scripts or `grep`/`jq` + `Read` with offset/limit.
- Prefer `pac unpack` → edit compact `.fx.yaml` (tens of KB). Raw-zip +
  `Controls/*.json` only when pac PA3011s.
- **Edit, don't rewrite** — never `Write` a full multi-hundred-KB JSON back.
- Inspect with `pa_scan_risks.py` / `pa_find_patches.py` / `pa_compare_builds.py`
  summaries, not eyeballs. Target one screen/control at a time.

## Toolkit (use before writing any ad-hoc script)

`~/.claude/scripts/powerapps/` — full index in its README.md:

| Script | Use |
|---|---|
| `pa_unpack.sh` / `pa_pack.sh` | unpack/pack wrappers (pack refuses to overwrite) |
| `pa_list_controls.py <src> [Screen]` | compact control table — read this instead of raw JSON |
| `pa_extract_formulas.py <src> [Screen]` | per-screen formula report — instead of raw JSON |
| `pa_find_patches.py <src> '<list>'` | every Patch/Collect/Remove against a list |
| `pa_scan_risks.py <src>` | flags known risky Power Fx patterns |
| `pa_validate_choices.py <src>` | hardcoded choice values vs schema |
| `pa_dedupe_props.py <src>` | strip duplicate keys (fixes PA3003) before pack |
| `pa_compare_builds.py <a> <b>` | diff two unpacked builds |

Docs in the same dir: `design_tokens.md`, `powerfx_cheatsheet.md`,
`delegation_cheatsheet.md`, `pac_compatibility.md`.
`~/.claude/scripts/powerapps-build/` — control template library + reference
build script (read the LESSON in build-workflows.md first).

## Role division (when Codex is available)

| Claude owns | Codex owns |
|---|---|
| Human checkpoint questions | Power Fx formula debugging |
| App architecture and data model | .msapp unpack/pack/verify workflows |
| Screen layout and YAML structure | CLI tooling and build commands |
| Navigation wiring review | Silent failure diagnosis |
| Prompt rewriting · project reference | Formula refactoring · trace analysis |
| Pre-flight and post-build UX review | Build verification · SharePoint writes |

When Codex is not available: Claude takes both columns.
