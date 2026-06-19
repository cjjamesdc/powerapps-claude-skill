# Power Apps Canvas Build Toolkit

Reusable assets for building/editing NZPP Power Apps Canvas .msapp files on the charlesjames machine.

## What's here

### `templates/` — harvested control JSON
One sample of each control type, extracted from working OT builds. Use these as clone-and-customize templates when authoring new controls.

| File | Source | Template version | Use for |
|---|---|---|---|
| `screen_sample.json` | OT Desktop | screen | Top-level screen wrapper |
| `groupContainer_sample.json` | seed | groupContainer v1.5.0 | Containers (`conAdmin`, etc.) — strip auto-layout properties for absolute positioning |
| `label_sample.json` | OT Desktop | label v2.5.1 | Labels (also background rectangles via Fill+no Text) |
| `button_sample.json` | OT Desktop | button v2.2.0 | All buttons |
| `text_sample.json` | OT Desktop | text v2.3.2 | Text inputs (single-line or multi-line via Mode) |
| `dropdown_sample.json` | OT Desktop | dropdown v2.3.1 | `cmb*` controls (combo box alternate from handoff spec) |
| `datepicker_sample.json` | OT Mobile | datepicker v2.6.0 | `dte*` date pickers |
| `gallery_sample.json` | OT Desktop | gallery v2.15.0 | Galleries (`gal*`) |

### `example_build_si3231.py`
Working Python build script from the 2026-05-21 SI3231 rebuild. Pattern:
1. Set up working directory from a base .msapp (OT Desktop = good template-rich starting point)
2. Strip the OT-specific Controls/N.json files
3. Update Controls/1.json (App): clear OnStart, set StartScreen
4. Update References/Templates.json: register any needed templates not in base
5. Author new Controls/N.json using the `make()` helper to clone+customize harvested templates
6. Update Properties.json, Header.json, PublishInfo.json, remove checksum.json
7. Pack as zip with .msapp extension

## Key build rules (also in `~/.claude/commands/powerapps.md`)

1. **NEVER use .NET 10.** Use `/private/tmp/pac129/pac` (.NET 8) for unpack only.
2. **Pack via raw zip**, not pac — `zip -r output.msapp . -x "*.DS_Store"`
3. **Edit Controls/*.json, NOT Src/*.pa.yaml** — modern .msapp has both; the YAML is read-only viewing per Microsoft.
4. **Cannot create a blank Canvas app programmatically** — only Studio does that. Inherit from a populated working build instead.
5. **Studio's export-to-.msapp can silently drop controls** — that's a Studio cloud-sync bug. Don't rely on Studio export to give you a populated seed. Use an existing populated build.
6. **Hidden helper buttons** — Opacity=0, Visible=true, X=-9999. NOT Visible=false (timers don't fire when invisible).
7. **groupContainer with absolute positioning** — strip the LayoutAlignItems / LayoutDirection / LayoutGap rules; set VariantName to ''.

## Refreshing the template library

When Power Apps updates control templates, the harvested samples here go stale. To refresh:

```bash
# Find the newest working build
ls -lt "/Users/charlesjames/Desktop/Coding/Rotating Roster NZPP/NZPPOT/powerapps/"*.msapp | head -3

# Unpack
mkdir /tmp/refresh && cd /tmp/refresh
unzip -q "/path/to/newest.msapp"

# Re-harvest using the same approach as example_build_si3231.py:
#   walk every Controls/*.json, find one of each template type, save to templates/
```
