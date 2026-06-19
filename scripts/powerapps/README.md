# Power Apps reusable scripts

Helpers for inspecting, editing, and packing Power Apps Canvas apps.
Built up from the NZPP_OT_Roster + NZPP_OT_Mobile work. Reuse before re-discovering.

Hosted at https://github.com/cjjamesdc/power-apps-toolchain

All scripts assume:
- `pac` CLI installed at `~/.dotnet/tools/pac`
- Source dirs follow the `pac canvas unpack` layout (`<dir>/Src/*.fx.yaml`, `<dir>/CanvasManifest.json`)

> ⚠️ **macOS users: pin pac to v1.29.11** (1.29.10 also fine). Not because 2.x is broken — it isn't anymore (2.7.4 runs fine on .NET 10, verified 2026-05-28) — but because 1.29.x runs on .NET 8 OR 10 with zero config and produces the `.fx.yaml` format these scripts target. 2.x requires .NET 10 and switches to `.pa.yaml`. See [`pac_compatibility.md`](pac_compatibility.md) for details and the reinstall command.
>
> ⚠️ **`pac canvas pack` / `pac canvas unpack` are deprecated** by Microsoft (replacement: Power Platform Git Integration).
> They still work today on pac 1.29.10. When Microsoft pulls them, the toolchain needs rewriting against the Git-integration model.

## Quick reference

### Inspection / editing existing apps

| Script | Purpose |
|---|---|
| `pa_unpack.sh <msapp> [out]` | Unpack `.msapp` → editable YAML. Defaults to `/tmp/pa_unpack/<name>`. |
| `pa_pack.sh <src> <new_msapp>` | Pack source → new `.msapp`. Refuses to overwrite (never-overwrite rule). |
| `pa_extract_formulas.py <src> [Screen]` | Per-screen report of every OnSelect/OnVisible/Items/etc formula. |
| `pa_list_controls.py <src> [Screen]` | Table of controls with type, X/Y/W/H/ZIndex/Visible. |
| `pa_dedupe_props.py <src>` | Strip duplicate property keys (fixes PA3003 before pack). |
| `pa_compare_builds.py <src_a> <src_b> [--include-layout]` | Diff two unpacked builds. |
| `pa_find_patches.py <src> '<list name>'` | Find every Patch/Collect/Remove/UpdateIf/ForAll against a list. |
| `pa_scan_risks.py <src>` | Scan for known risky Power Fx patterns. HIGH/MED/LOW severity. |
| `pa_validate_choices.py <src>` | Check hardcoded choice values against known Microsoft Lists schema. Edit `KNOWN` dict to match live. |

### Building novel apps

| Script | Purpose |
|---|---|
| `pa_init_app.sh <Name> <out.msapp>` | Bootstrap a brand-new canvas app from the NZPP templates (palette + Login stub + manifest). |
| `pa_scaffold_screen.py <Name> <prefix>` | Generate a new screen YAML stub with header, gloss gradient, bottom nav, and safe-area buffers. Pipe to stdout. |
| `templates/App.fx.yaml` | Pre-wired green palette, response-button colors, session-state vars. |
| `templates/CanvasManifest.json` | Phone portrait 640×1136, scale-to-fit, locked orientation. |

### Reference docs

| File | Purpose |
|---|---|
| `design_tokens.md` | Single source of truth for NZPP palette, typography, spacing, geometry, naming conventions. Check here BEFORE hardcoding any color or size. |
| `powerfx_cheatsheet.md` | Common Power Fx patterns (Patch shapes, ForAll, conditionals, the "no early return" guard pattern). |
| `delegation_cheatsheet.md` | Which SharePoint operations delegate vs silently cap at 500 rows. NZPP-specific watchouts. |

## Workflow

```
1. INSPECT first — never edit without inspection
   pa_unpack.sh <file.msapp>
   pa_list_controls.py <src> ScreenName
   pa_extract_formulas.py <src> ScreenName

2. SCAN for known issues before proposing fixes
   pa_scan_risks.py <src>
   pa_validate_choices.py <src>
   pa_find_patches.py <src> 'NZPP Offer Log'

3. EDIT (Edit tool / Python regex on YAML)

4. DEDUPE before packing (avoids PA3003)
   pa_dedupe_props.py <src>

5. PACK to NEW filename
   pa_pack.sh <src> /path/to/new_version.msapp

6. COMPARE against previous build to verify intended changes only
   pa_compare_builds.py <previous_src> <new_src>
```

## See also

- `memory/skill_powerapps_workflow.md` — full workflow + traps + NZPP-specific checks
- `memory/project_nzpp_ot_powerapp.md` — desktop app project notes
- `memory/project_nzpp_ot_mobile.md` — mobile app project notes + build genealogy
- `memory/feedback_powerapps_quirks.md` — known runtime quirks
- `memory/feedback_msapp_build_naming.md` — never-overwrite rule
- `memory/feedback_confirm_schema_changes.md` — pause before SharePoint schema changes
