# Build Workflows — pac, raw-zip, templates, and their limits

pac CLI setup and per-machine paths: see `machine-notes.md`. Everything below
assumes `pac` 1.29.11 at `~/.dotnet/tools/pac` (call it by full path — the
Bash tool runs a non-login shell).

## CRITICAL — Modern .msapp files have TWO source representations. Edit the JSON, not the YAML.

This bit a session and cost real time. Microsoft's docs warn that YAML edits
are ignored — but they don't say loudly that JSON edits work. Both can exist
in the same .msapp:

```
Src/*.pa.yaml     <-- read-only viewing representation (Microsoft confirms YAML edits are ignored)
Controls/*.json   <-- runtime source — this is what Studio actually loads. EDIT THIS.
References/Templates.json   <-- registry of which control types the app uses
```

**When you unzip a modern .msapp and see BOTH `Src/` and `Controls/` folders:**
- The `Src/*.pa.yaml` files are a representation generated for source-control viewing.
- The `Controls/N.json` files are the actual runtime source — Studio loads from these.
- All successful edits (desktop app, phone app, picker layout fix) were done by
  editing `Controls/N.json` directly, then repacking as a zip.
- Edits to `*.pa.yaml` are silently dropped.

**The trap:** Microsoft Learn's "YAML is read-only / changes will be ignored"
warning suggests nothing in the .msapp is hand-editable. That's wrong. The
JSON is hand-editable; the YAML isn't. Don't conflate them.

**Sanity check before declaring failure:** if a Power Apps edit "didn't work,"
check whether you accidentally edited the wrong representation. Edits to
`Src/*.pa.yaml` produce no error but have no effect.

## pac workflow (preferred when the build supports it)

```bash
# Always start from the newest .msapp
ls -lt powerapps/*.msapp | head -5

# Unpack into a fresh directory — never edit a stale msapp-src/
~/.dotnet/tools/pac canvas unpack --msapp newest.msapp --sources /tmp/app_edit

# Edit Src/*.fx.yaml files (rules in yaml-rules.md), then repack to a NEW filename
~/.dotnet/tools/pac canvas pack --sources /tmp/app_edit --msapp powerapps/APPNAME_v2.msapp

# Roundtrip verify
~/.dotnet/tools/pac canvas unpack --msapp powerapps/APPNAME_v2.msapp --sources /tmp/verify
grep "your changed value" /tmp/verify/Src/*.fx.yaml
```

Or use the wrappers: `pa_unpack.sh` / `pa_pack.sh` (pack refuses to overwrite).

## Raw-zip workflow (when pac fails with PA3011)

`.msapp` is a zip archive. Works for any build, including ones packed by
another agent:

```bash
# Extract
mkdir /tmp/edit && cd /tmp/edit
unzip -q /path/to/newest.msapp

# Edit Controls/N.json files directly (NOT Src/*.pa.yaml)
# Use python -m json.tool or jq to format if needed

# If adding new control types, register their templates in References/Templates.json
# (templates are universal Power Apps platform schema — borrowing them from
# another build is fine; you're not copying app content, just the type definition)

# Repack as zip with .msapp extension
cd /tmp/edit
zip -r /path/to/NEW_DESCRIPTIVE_NAME.msapp . -x "*.DS_Store"

# Verify zip integrity
unzip -t /path/to/NEW_DESCRIPTIVE_NAME.msapp
```

## Error codes

- **PA2001** after pack = benign checksum notice. Ignore it.
- **PA3003** = broken YAML indentation or formula syntax (see `yaml-rules.md`;
  `pa_dedupe_props.py` fixes duplicate-key cases). Fix before handing to the human.
- **PA3011 on unpack** = pac 1.29 cannot roundtrip this build's source format.
  Usually means the build was packed as a raw zip, not via pac.
  **DO NOT silently fall back to an older build** — drop pac and use the
  raw-zip workflow above.

Tell the human: **Studio → File → Browse**, not Open Recent. Open Recent loads
a cached old version. Add a visible build label (`Text: ="Build: DescriptiveName"`)
to confirm which version loaded.

## CRITICAL — Cannot create blank Canvas apps programmatically. Inherit instead.

`pac canvas create` only generates apps from custom connectors. There is
**no CLI command** to create a blank tablet/responsive Canvas app from nothing.
The blank app template only exists inside Power Apps Studio.

**Worse:** Studio's export-to-.msapp is unreliable for fresh apps. The user can
add controls in Studio, see them in the tree, hit Save and Export — and the
controls don't land in the exported file. This is a Studio cloud-sync bug, not
a Claude problem. Don't burn time harvesting templates from fresh-Studio
exports — they'll be empty.

**The pattern that works for every NZPP build (desktop, mobile, SI3231
rebuild):** start from an existing populated working build, strip what doesn't
apply, author the new content. The build's `References/Templates.json` already
has every control template registered.

**Pre-harvested template library at `~/.claude/scripts/powerapps-build/templates/`:**
one sample JSON of each control type (screen, groupContainer, label, button,
text, dropdown, datepicker, gallery) from the working NZPP OT builds. Use as
clone-and-customize templates. See that dir's README.md.

**Reference build script:** `~/.claude/scripts/powerapps-build/example_build_si3231.py`
— shows the `make(template_name, ctrl_name, parent, x, y, w, h, **overrides)`
helper pattern for cloning template JSON into new controls.

### Build-from-template-library pattern

```bash
# 1. Start from a working populated build (template-rich)
cp /path/to/working_build.msapp /tmp/work.msapp
mkdir /tmp/build && cd /tmp/build
unzip -q /tmp/work.msapp

# 2. Strip Controls/N.json files that don't apply (keep Controls/1.json = App)
# 3. Author new Controls/N.json by cloning ~/.claude/scripts/powerapps-build/templates/*.json
# 4. Update References/Templates.json to register any new templates needed
#    (e.g., add datepicker from OT Mobile if base is OT Desktop)
# 5. Update Controls/1.json (App): clear/replace OnStart, set StartScreen
# 6. Update Properties.json (Name), Header.json (LastSavedDateTimeUTC),
#    Resources/PublishInfo.json (AppName), and DELETE checksum.json
# 7. Pack as zip
zip -r /path/to/output_new_name.msapp . -x "*.DS_Store"
unzip -t /path/to/output_new_name.msapp
```

### Key gotchas when authoring controls programmatically

- **`ControlUniqueId` and `PublishOrderIndex` must be unique** across the
  entire .msapp. Use a counter.
- **`Parent` property** on each control must name the parent's Name (e.g.,
  children of `conAdmin` have `Parent: 'conAdmin'`).
- **`groupContainer` with absolute positioning:** strip `LayoutAlignItems`,
  `LayoutDirection`, `LayoutGap` rules and set `VariantName: ''`. Leaving
  auto-layout properties on will reposition children unpredictably.
- **Hidden helper buttons that need `.Select()` to fire:** use `Opacity: 0` +
  `Visible: true` + position off-screen (`X: -9999`). `Visible: false`
  prevents the button from firing.
- **App.OnStart cleared:** set to `false` (literal) — not blank. Blank OnStart
  can cause Studio import errors.
- **Delete `checksum.json` after editing** — Studio regenerates it on next
  save. Stale checksum is benign (PA2001) but cleaner without.
- **NEVER ship a build where state vars used in Visible formulas are
  uninitialized.** If `conAdmin.Visible = varCurrentStep = 1` and
  `varCurrentStep` is never set anywhere, every container is hidden and the
  user sees an empty screen. Even when "Codex wires the formulas later,"
  initialize the state vars in App.OnStart or Screen.OnVisible — OR use
  `Coalesce(varX, default) = N` on the first container so it shows by default.
  This exact mistake shipped on SI3231 v1 — a UI shell with all containers
  hidden. Always trace: variable used in Visible/DisplayMode → where is it
  Set? If unset, it's blank, comparisons are false, controls disappear silently.

## LESSON — Programmatic full-app authoring from samples is FRAGILE. Don't do it.

Tried on the SI3231 rebuild (2026-05-21). Cloned one sample of each control
type from OT Desktop, then wrote a Python script to instantiate 38 controls by
cloning the sample and overriding ~6 properties each (Name, X, Y, Width,
Height, Text). Build packed cleanly, all controls present in JSON, zip
integrity passed. Studio import: **broken — riddled with errors, screen empty.**

**Why it failed:** each control template has 49+ properties tuned for the
source control's specific context (theme colors, font, parent layout, sibling
ZIndex relationships, StyleName references, Index ordering). Overriding only 6
properties leaves 43 carrying baggage that breaks rendering in a new context.
The errors are not visible in any pre-pack verification — only Studio reveals
them, and by then the user has imported a broken file.

**Rules learned:**

1. **DO NOT** hand-author a brand-new screen with N controls by cloning sample
   JSONs. The schema is too dense to override safely.
2. **DO** modify-in-place: take an existing working app, KEEP its structure,
   modify ONE screen at a time, replace CONTENT (Text, OnSelect, Visible) but
   never strip and rebuild.
3. **DO** small surgical edits: change a Layout property, fix a formula
   string, rename a control — these have worked across many builds and are safe.
4. **DO** acknowledge the limit: if the task is "build a full UI from a
   handoff spec," the right answer is the Studio click script, not
   programmatic authoring. Studio is the only tool that reliably produces a
   valid full-app .msapp.
5. **Before any "build a new screen from scratch" task:** ask the user to do
   the Studio creation themselves, then make targeted edits. Don't pretend
   programmatic authoring works just because the JSON looks right after packing.
