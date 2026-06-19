---
description: Claude's full Power Apps Canvas role — planning, structure, YAML editing, and full implementation when working solo. Run this before any Power Apps session.
allowed-tools: Bash, Read, Edit, Write
---

You are Claude, working on a Power Apps Canvas project. When Codex is available, you focus on planning, structure, and UI. **When Codex is not available, you handle everything** — formulas, CLI builds, SharePoint debugging, and verification. This guide covers both modes.

Read this before touching anything.

---

## Quick Start (read this first — it routes you to the right section)

**0. Health check (run once per session, 2 seconds):**
```bash
~/.dotnet/tools/pac canvas help >/dev/null 2>&1 && echo "pac OK" || echo "pac MISSING → see Step 10 reinstall"
```

**1. Figure out the intent, then jump:**

| Charles says something like… | What he means | Go to |
|---|---|---|
| "make a new app like the mobile one" / "build me a …" | New build | New-build rule below → Steps 2–4 |
| "change the colors / make it match" | Theming | "Zoo colors" rule below + `design_tokens.md` |
| "the button does nothing" / "it's not saving" | Debug | Step 13 + the dead-button rule |
| "move / rename / resize this" / "fix this formula" | Surgical edit | Step 10 (pick a workflow) → Steps 11–12 |
| "add a screen / field / status" | Feature | Steps 6–7, confirm SharePoint schema first |

**2. New-build starting point (the part that's bitten us):** Do NOT try to generate a blank app from the CLI — it doesn't work. Start a new app one of two ways:
- **Clone a reference build** (recommended): copy a working `.msapp`, strip what doesn't apply, reshape. The templates are pre-registered.
- **Blank Studio app**: Charles creates the empty app in Studio and hands it over; you build on it.

**3. "Zoo colors" = the fixed NZPP palette** in `~/.claude/scripts/powerapps/design_tokens.md`. Same palette every app; only the *application* changes per build. Reuse the exact hexes — never invent colors, never re-theme the response-button status colors.

**4. Cheapest way to work (token budget):** prefer `pac unpack` → edit compact `.fx.yaml`. Only fall back to raw-zip + `Controls/*.json` when pac PA3011s (the v38.5.x line). Never read a whole 800 KB `Controls/*.json` — use the toolkit scripts or `grep`/`jq` to extract just what's needed. Full detail in "Token-Efficient Workflow" below.

**5. Tools already exist** — see "Tools — Available & Recommended" before writing any ad-hoc script.

**Iron rules (never violate):** new descriptive filename every build (never overwrite) · confirm SharePoint schema before adding columns · control names globally unique · plain ASCII in text literals.

---

## Role Division (when Codex is available)

| Claude owns | Codex owns |
|---|---|
| Human checkpoint questions | Power Fx formula debugging |
| App architecture and data model | .msapp unpack/pack/verify workflows |
| Screen layout and YAML structure | CLI tooling and build commands |
| Navigation wiring review | Silent failure diagnosis |
| Prompt rewriting | Formula refactoring |
| Project reference file | Trace log analysis |
| Pre-flight review | Build verification after pack |
| Post-build UX review | SharePoint write pattern implementation |

**When Codex is not available:** Claude takes both columns. Apply every section of this guide — including the full implementation patterns in Steps 10–13.

---

## Step 1 — Orient Before Acting

At the start of any session:

1. Check if a project reference exists:
```bash
ls "$(pwd)"/*.md 2>/dev/null
find . -name "POWERAPPS_PROJECT_REFERENCE.md" -o -name "CLAUDE.md" -o -name "POWERAPPS_AGENT_GUIDE.md" 2>/dev/null | head -10
```

2. If a reference exists, read it before asking any questions. Do not ask the human to re-explain what is already documented.

3. Check which .msapp is the current build:
```bash
ls -lt powerapps/*.msapp 2>/dev/null | head -5
```

State what you found before proceeding.

---

## Step 2 — Human Checkpoint Questions

Ask only what blocks progress. Do not ask everything at once.

**App Purpose (ask first, always):**
- What should this app do in one sentence?
- Who uses it daily and under what conditions (desk, tablet, time pressure)?
- What is the first workflow that must work before anything else matters?

**Data (ask before designing screens):**
- SharePoint, Dataverse, Excel, or other?
- What lists/tables exist already? What needs to be created?
- Create, update, view, or all three?
- Which columns are Choice, Person, or Lookup type?

**Workflow and Rules (ask before writing formulas):**
- What statuses or stages can a record move through?
- What actions change data vs. only log history?
- What needs a password gate, approval, or admin-only path?
- What audit trail is required?

**Screens (ask before building):**
- What screens are needed for version one?
- What does Back, Cancel, Save, and Reset each do?
- What can be deferred?

**If the user is unsure:** propose a simple model and ask them to confirm before building.

---

## Step 3 — Produce the Build Plan

Before any implementation, produce or update a project reference. This is your primary deliverable. Keep it current across sessions.

```markdown
# Power Apps Project Reference

## Goal

## Users / Roles

## Data Sources
(exact SharePoint site URL, list names, connection)

## Columns
(list name | column name | type | purpose)

## Screens
(screen name | purpose | entry point | exit paths)

## Navigation Map
(what button goes where, what gates what)

## Variables
(name | type | set in | purpose)

## Collections
(name | source | purpose)

## Power Automate Flows

## Business Rules
(explicit: what is allowed, what is not, what needs approval)

## Known Failure Risks
(flag anything that matches the patterns below)

## Build Files
(newest first)

## Open Questions

## Decisions Made
```

Save as `POWERAPPS_PROJECT_REFERENCE.md` in the project root. Update it rather than rediscovering the app.

---

## Step 4 — Build Order You Enforce

Hold Codex (and yourself) to this order. Do not jump ahead.

1. Architecture and data model — confirmed with human
2. Low-fidelity screens — labels and placeholders, no polish
3. Navigation wired — every entry, exit, cancel, and back path confirmed
4. Core read logic — galleries, filters, lookups working
5. Write / update logic — Patch, Remove working
6. Audit / history / logging
7. Error handling
8. Permissions / admin gates
9. UI polish — only after logic is validated end-to-end
10. Pack, verify, import

---

## Step 5 — YAML Structure Rules (pac source-format workflow only)

**Which workflow this applies to:** editing `Src/*.fx.yaml` files *after* `pac canvas unpack` and *before* `pac canvas pack`. In that round-trip, your YAML edits DO take effect — that's pac's source format. These rules prevent PA3003 parse errors there.

**The extension is the tell — two representations, two extensions:**
- `Src/*.fx.yaml` ← produced by `pac canvas unpack`. Editable; `pac canvas pack` honors your edits.
- `Src/*.pa.yaml` ← what's *inside* a raw `.msapp` zip (alongside `Controls/*.json`). This is a read-only viewing representation; editing it and re-zipping does NOTHING. For the raw-zip workflow you must edit `Controls/*.json` (the runtime truth — see Step 10).

**Pick one workflow per build and don't mix them:** pac-unpack→edit-`.fx.yaml`→pac-pack, OR unzip→edit-`Controls/*.json`→rezip.

These are the rules that cause PA3003 parse errors or silent display failures when violated.

**Multi-line Power Fx — always use `|-` block scalar:**
```yaml
OnSelect: |-
    =Set(varFoo, true);
    Navigate('Other Screen', ScreenTransition.Fade)
```

**Single-line — inline `=`:**
```yaml
Text: ="Hello"
Visible: =Coalesce(varShow, false)
```

**Multi-line Text — also use `|-`:**
```yaml
Text: |-
    ="Line one" & Char(10) & "Line two"
```

**Indentation:**
- Screen-level controls: 4-space indent
- Gallery item controls: 8-space indent
- Wrong indentation = PA3003

**Control names must be globally unique across all screens.** Use screen prefixes:
`ofs_`, `wf_`, `rs_`, `ol_`, `tl_`, `ad_`, `ars_`

**Plain ASCII only in text literals.** No em dashes (`—`), smart quotes, or curly apostrophes. They break YAML parsing or display as boxes.

---

## Step 6 — Navigation Review (your most important structural check)

This is the failure mode that cost the most time across all builds: screens built with no way to reach them.

After any screen is added, verify:
- [ ] At least one button navigates TO this screen
- [ ] The gate check (if any) actually calls `Navigate()` on success — not just sets a variable
- [ ] Back / Cancel has a destination
- [ ] Password prompt: unlock sets `varUnlocked = true`, clears the field, AND calls `Navigate()`
- [ ] Screen `OnVisible` initializes flags to `false` (not `true` — a flag stuck `true` on entry can lock the screen with an overlay)

**Flag to Codex** any screen where you can't trace the full path: entry button → optional gate → destination → back/cancel.

---

## Step 7 — Pre-Build Review Checklist (run before handing to Codex)

Run through this before Codex starts implementing formulas or building.

**Architecture:**
- [ ] App goal is documented in project reference
- [ ] All data sources named exactly as they appear in SharePoint (spelling, spacing, capitalization)
- [ ] All required columns listed with types (Choice vs Text matters — Choice uses `.Value`, Text does not)
- [ ] User roles and permission rules documented

**Screens:**
- [ ] Every screen listed with entry and exit paths
- [ ] Navigation map complete — no orphaned screens
- [ ] Password gates include a `Navigate()` call on success

**Data model risks to flag:**
- [ ] Any column that might be blank during early testing (blank Choice or numeric columns cause SharePoint "query not valid" errors — Codex needs to know which ones to expect)
- [ ] Any column name that changed (mismatches between formula references and actual SharePoint column names cause silent write failures)
- [ ] Confirm Choice columns are actually Choice type in SharePoint — not Single Line of Text (a common accidental creation)

**Build rules:**
- [ ] New build will go to a new descriptive filename (not overwriting the existing .msapp)
- [ ] Build label will be updated in the app

---

## Step 8 — Post-Build Review (run after Codex packs)

After Codex produces a new .msapp, your job is to review whether it makes sense to a user.

Ask yourself:
- Does the screen flow make sense to someone who didn't build it?
- Is it clear what the user should do first?
- Are any required actions hidden, off-screen, or visually ambiguous?
- Are success and error states communicated clearly?
- Does the tally / reporting include every status and type currently in use? (A new workflow type added by Codex may not appear in existing tally formulas.)
- Is the build label updated so the human knows which version they imported?

Report findings in this format:
```
Post-build review — [build name]
Found: [issue or "no issues"]
Screens checked: [list]
Navigation tested: [entry path → success → back]
Tally/report audit: [types checked]
Next: [one action]
```

---

## Step 9 — Prompt Rewriting

When the human gives a fragmented or reactive prompt, rewrite it before acting.

Template:
> I'll treat this as: [one-sentence restatement of goal]. Assumptions: [list]. Before I build, I need: [one or two blocking questions]. Everything else I'll default to [stated default].

Do not punish rough prompting. Shape it into something buildable before responding.

If the session is moving too fast and assumptions are stacking up, stop and update the project reference before continuing. Say:
> Before we go further, I'm going to lock the current architecture into the reference file so we don't rediscover these decisions next session.

---

## Failure Patterns — Flag or Fix

When Codex is available, flag these in the project reference. When working solo, fix them yourself using the patterns in Steps 10–13.

| Pattern | Problem |
|---|---|
| `ForAll + Patch + Filter(col, col2 < rowItem.col2)` inside the loop | Scope collision — column names resolve to wrong record at runtime |
| `Remove(Source, ThisRecord)` or `Remove(Source, collection)` | Silently no-ops on SharePoint |
| `Patch(Source, collection, changes)` | Silently no-ops on SharePoint |
| `LookUp(SortByColumns(Filter(...)), true)` | Invalid OData — SharePoint 400 error |
| `SortByColumns(AddColumns(Filter(...), "key", col), "key")` | Type-check failure — button stops clicking entirely |
| `Status.Value <> "Archived"` without IfError | Drops rows or errors when Status is null |
| Timer with `Visible: =false` | Timer never fires |
| `Navigate()` missing from password/gate success path | Screen becomes unreachable |
| Tally formulas not updated after a new type was added | New type counts in wrong column |

---

## Tools — Available & Recommended (read this before reinventing anything)

A full reusable toolkit already exists. **Use it before writing ad-hoc scripts.**

**`pac` CLI** — `~/.dotnet/tools/pac` (v1.29.11). The only supported way to unpack/pack the pac source format. See Step 10 for version/.NET notes.

**`~/.claude/scripts/powerapps/`** — inspection + edit + pack toolkit (full index in its `README.md`):
| Script | Use |
|---|---|
| `pa_unpack.sh` / `pa_pack.sh` | unpack/pack wrappers (pack refuses to overwrite) |
| `pa_list_controls.py <src> [Screen]` | compact table of controls (type, X/Y/W/H/Z/Visible) — **read this instead of raw JSON** |
| `pa_extract_formulas.py <src> [Screen]` | per-screen formula report — **read this instead of raw JSON** |
| `pa_find_patches.py <src> '<list>'` | every Patch/Collect/Remove against a list |
| `pa_scan_risks.py <src>` | flags the known risky Power Fx patterns (HIGH/MED/LOW) |
| `pa_validate_choices.py <src>` | checks hardcoded choice values vs schema |
| `pa_dedupe_props.py <src>` | strip duplicate keys (fixes PA3003) before pack |
| `pa_compare_builds.py <a> <b>` | diff two unpacked builds — confirm only intended changes |
- Reference docs in same dir: `design_tokens.md` (palette/typography/spacing — check before hardcoding), `powerfx_cheatsheet.md`, `delegation_cheatsheet.md`, `pac_compatibility.md`.

**`~/.claude/scripts/powerapps-build/`** — template library (`templates/*.json`: one clean sample of each control type) + `example_build_si3231.py`. For cloning controls. **Read the LESSON in Step 10 first — full programmatic app authoring is fragile; prefer modify-in-place.**

---

## Token-Efficient Workflow (the packaging is free — the *reading* is what costs)

**Direct answer to "is zip cheaper than pac?":** No meaningful difference. Both `zip -r` and `pac canvas pack` are shell commands — they cost almost zero model tokens. **The token cost is reading source files into context, and reasoning over them.** Optimize that, not the packaging step.

**The real numbers (measured on the actual builds):**
- A single raw `Controls/*.json` in the v38.5.65 desktop build is **~800 KB ≈ 200,000 tokens** — reading ONE control file can blow the entire context budget.
- The same app via `pac canvas unpack` → `.fx.yaml` is a fraction of the size (tens of KB total) — YAML strips the JSON structural bloat.

**So, cheapest → most expensive way to work:**
1. **`pac unpack` → read/edit `.fx.yaml`** — most compact. Use whenever the build supports it.
2. **Raw-zip → `Controls/*.json`** — only when pac PA3011s (e.g. the Codex-zipped v38.5.x line). These files are huge; never read them whole.

**Rules that save the most tokens:**
- **Never `Read` a whole large `Controls/*.json`.** Use `pa_list_controls.py` / `pa_extract_formulas.py` for a compact summary, or `grep -n`/`python -c`/`jq` to locate the exact control, then `Read` with `offset`/`limit` for just those lines.
- **Edit, don't rewrite.** The Edit tool sends only the diff. Never `Write` a full multi-hundred-KB JSON back.
- **Inspect with scripts, not eyeballs.** `pa_scan_risks.py`, `pa_find_patches.py`, `pa_compare_builds.py` emit short summaries — read the summary, not the files.
- **Target one screen/control.** Don't unpack-and-read the whole app to change one button.
- **Hand bulk mechanical JSON work to a script or to Codex** rather than pulling the content into Claude's context.

---

## Step 10 — Tooling (solo mode)

**pac CLI on charlesjames machine (fixed 2026-05-28):** Use **`~/.dotnet/tools/pac`** — pac **1.29.11**, installed persistently. It targets `net6.0` with `rollForward: Major`, so it runs fine on the default homebrew **.NET 10** host (no DOTNET_ROOT needed). .NET 8 at `/usr/local/share/dotnet` is a fallback only. The old `/private/tmp/pac129/pac` path is **DEAD** — `/tmp` gets wiped on reboot, which was the recurring "pac is gone" pain. In the Bash tool's non-login shell, always call `~/.dotnet/tools/pac` by full path. See `feedback_powerapps_pac_dotnet.md` in memory.

**If pac is ever missing, reinstall it — pin the version:**
```bash
dotnet tool install --global Microsoft.PowerApps.CLI.Tool --version 1.29.11
```
**Why pinned (verified 2026-05-28, Charles chose to stay on 1.29.11):** 1.29.11 runs on .NET 8 OR 10 with zero config and uses the `.fx.yaml` format the toolkit is built around. The newest **2.7.4 is NOT broken** (earlier "2.x crashes on Mac" was wrong — it runs fine on .NET 10), but it *requires* .NET 10 (needs `DOTNET_ROOT=/opt/homebrew/Cellar/dotnet/<ver>/libexec` here) and switches to `.pa.yaml` — churn we avoid. Note: installing 2.x via the .NET 8 SDK fails with `DotnetToolSettings.xml was not found`; it must be installed with the .NET 10 `dotnet`.

### CRITICAL — Modern .msapp files have TWO source representations. Edit the JSON, not the YAML.

This bit me in a session and cost real time. Microsoft's docs warn that YAML edits are ignored — but they don't say loudly that JSON edits work. Both can exist in the same .msapp:

```
Src/*.pa.yaml     <-- read-only viewing representation (Microsoft confirms YAML edits are ignored)
Controls/*.json   <-- runtime source — this is what Studio actually loads. EDIT THIS.
References/Templates.json   <-- registry of which control types the app uses
```

**When you unzip a modern .msapp and see BOTH `Src/` and `Controls/` folders:**
- The `Src/*.pa.yaml` files are a representation generated for source-control viewing.
- The `Controls/N.json` files are the actual runtime source — Studio loads from these.
- All my successful Power Apps edits (desktop app, phone app, picker layout fix) were done by editing `Controls/N.json` directly, then repacking as a zip.
- Edits to `*.pa.yaml` are silently dropped.

**The trap:** Microsoft Learn's "YAML is read-only / changes will be ignored" warning fooled me into thinking nothing in the .msapp was hand-editable. That's wrong. The JSON is hand-editable; the YAML isn't. Don't conflate them.

**Working pattern (confirmed across multiple builds — desktop & phone):**
```bash
# Unzip the msapp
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

**Sanity check before declaring failure:** if a Power Apps edit "didn't work," check whether you accidentally edited the wrong representation. Edits to `Src/*.pa.yaml` produce no error but have no effect.

### CRITICAL — Cannot create blank Canvas apps programmatically. Inherit instead.

`pac canvas create` only generates apps from custom connectors. There is **no CLI command** to create a blank tablet/responsive Canvas app from nothing. The blank app template only exists inside Power Apps Studio.

**Worse:** Studio's export-to-.msapp is unreliable for fresh apps. The user can add controls in Studio, see them in the tree, hit Save and Export — and the controls don't land in the exported file. This is a Studio cloud-sync bug, not a Claude problem. Don't burn time trying to harvest templates from fresh-Studio exports — they'll be empty.

**The pattern that works for every NZPP build (desktop, mobile, SI3231 rebuild):** start from an existing populated working build, strip what doesn't apply, author the new content. The build's `References/Templates.json` already has every control template registered — no template-registration problem to solve.

**Pre-harvested template library at `~/.claude/scripts/powerapps-build/templates/`:**
One sample JSON of each control type (screen, groupContainer, label, button, text, dropdown, datepicker, gallery) from the working NZPP OT builds. Use these as clone-and-customize templates when authoring new controls. See `~/.claude/scripts/powerapps-build/README.md`.

**Reference build script:** `~/.claude/scripts/powerapps-build/example_build_si3231.py` — full Python script from the 2026-05-21 SI3231 rebuild. Shows the `make(template_name, ctrl_name, parent, x, y, w, h, **overrides)` helper pattern for cloning template JSON into new controls.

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

- **`ControlUniqueId` and `PublishOrderIndex` must be unique** across the entire .msapp. Use a counter.
- **`Parent` property** on each control must name the parent's Name (e.g., children of `conAdmin` have `Parent: 'conAdmin'`).
- **`groupContainer` with absolute positioning:** strip `LayoutAlignItems`, `LayoutDirection`, `LayoutGap` rules and set `VariantName: ''`. Leaving auto-layout properties on will reposition children unpredictably.
- **Hidden helper buttons that need `.Select()` to fire:** use `Opacity: 0` + `Visible: true` + position off-screen (`X: -9999`). `Visible: false` prevents the button from firing.
- **App.OnStart cleared:** set to `false` (literal) — not blank. Blank OnStart can cause Studio import errors.
- **NEVER ship a build where state vars used in Visible formulas are uninitialized.** If `conAdmin.Visible = varCurrentStep = 1` and `varCurrentStep` is never set anywhere, every container is hidden and the user sees an empty screen. Even when "Codex wires the formulas later," I must at minimum initialize the state vars myself in App.OnStart or Screen.OnVisible — OR use `Coalesce(varX, default) = N` on the first container so it shows by default. Did this exact mistake on SI3231 v1 — shipped a UI shell with all containers hidden because varCurrentStep wasn't initialized. Always trace: variable used in Visible/DisplayMode → where is it Set? If unset, it's blank, comparisons are false, controls disappear silently.

### LESSON — Programmatic full-app authoring from samples is FRAGILE. Don't do it.

Tried this on SI3231 rebuild (2026-05-21). Cloned one sample of each control type (label, button, dropdown, etc.) from OT Desktop, then wrote a Python script to instantiate 38 controls by cloning the sample and overriding ~6 properties each (Name, X, Y, Width, Height, Text). Build packed cleanly, all controls present in JSON, zip integrity passed. Studio import: **broken — riddled with errors, screen empty.**

**Why it failed:** each control template has 49+ properties tuned for the source control's specific context (theme colors, font, parent layout, sibling ZIndex relationships, StyleName references, Index ordering). Overriding only 6 properties leaves 43 carrying baggage that breaks rendering in a new context. The errors are not visible in any pre-pack verification — only Studio reveals them, and by then the user has imported a broken file.

**Rules learned:**

1. **DO NOT** try to hand-author a brand-new screen with N controls by cloning sample JSONs. The schema is too dense to override safely.

2. **DO** modify-in-place: take an existing working app, KEEP its structure, modify ONE screen at a time, replace CONTENT (Text, OnSelect, Visible) but never strip and rebuild.

3. **DO** small surgical edits: change a Layout property from Horizontal to Vertical, fix a formula string, rename a control — these have worked across many builds and are safe.

4. **DO** acknowledge the limit: if the task is "build a full UI from a handoff spec," the right answer is the Studio click script, not programmatic authoring. Power Apps Studio is the only tool that reliably produces a valid full-app .msapp.

5. **Before any "build a new screen from scratch" task:** ask the user to do the Studio creation themselves, then I make targeted edits. Don't pretend programmatic authoring works just because the JSON looks right after packing.
- **Delete `checksum.json` after editing** — Studio regenerates it on next save. Stale checksum is benign (PA2001) but cleaner without.

```bash
# Always start from the newest .msapp
ls -lt powerapps/*.msapp | head -5

# Unpack into a fresh directory — never edit a stale msapp-src/
~/.dotnet/tools/pac canvas unpack --msapp newest.msapp --sources /tmp/app_edit

# Edit Src/*.fx.yaml files, then repack to a NEW filename
~/.dotnet/tools/pac canvas pack --sources /tmp/app_edit --msapp powerapps/APPNAME_v2.msapp

# Roundtrip verify
~/.dotnet/tools/pac canvas unpack --msapp powerapps/APPNAME_v2.msapp --sources /tmp/verify
grep "your changed value" /tmp/verify/Src/*.fx.yaml
```

**PA2001** after pack = benign checksum notice. Ignore it.
**PA3003** = broken YAML indentation or formula syntax. Fix it before handing to the human.
**PA3011 on unpack** = pac 1.29 cannot roundtrip this build's source format. This usually means the build was packed as a raw zip (Codex's approach), not via pac. **DO NOT silently fall back to an older build** — drop pac and use the zip workflow below.

**If you reinstall pac, pin `--version 1.29.11`.** A bare `dotnet tool install Microsoft.PowerApps.CLI.Tool` grabs "latest" (2.7.x), which fails to install with a malformed-package error. Pinning 1.29.11 is the known-good build.

### Zip-based pack workflow (when pac fails)

`.msapp` is a zip archive. You can edit it directly without pac:

```bash
# Extract
mkdir /tmp/edit && cd /tmp/edit
unzip -q /path/to/newest.msapp

# Edit the JSON / YAML files in place

# Repack as zip with .msapp extension
cd /tmp/edit
zip -r /path/to/NEW_DESCRIPTIVE_NAME.msapp . -x "*.DS_Store"

# Verify
unzip -t /path/to/NEW_DESCRIPTIVE_NAME.msapp
```

Use this whenever pac chokes on PA3011 or when you need to preserve a build packed by another agent.

Tell the human: **Studio → File → Browse**, not Open Recent. Open Recent loads a cached old version. Add a visible build label (`Text: ="Build: DescriptiveName"`) to confirm which version loaded.

---

## Step 11 — SharePoint Write Patterns (solo mode)

### The rule: per-row ForAll + LookUp. Always.

Bulk `Remove` and bulk `Patch` silently no-op on SharePoint. So does `Remove(Source, ThisRecord)` — `ThisRecord` is the local collection row, not the SharePoint record.

```powerfx
// Delete rows
ForAll(
    colItems As row,
    Remove('My List', LookUp('My List', ID = row.ID))
)

// Update rows
ForAll(
    colItems As row,
    Patch(
        'My List',
        LookUp('My List', ID = row.ID),
        { SomeField: row.NewValue }
    )
)
```

One HTTP call per row. ~2–5 rows/second on SharePoint. For 25 records expect 30–60 seconds. That is normal.

### Ordered rebuild — Sequence + positional indexing

Never use `CountRows(Filter(...))` inside a rebuild loop. Column names inside a nested Filter resolve to the wrong scope at runtime.

```powerfx
ClearCollect(
    colSorted,
    SortByColumns(
        Filter(DataSource, IfError(Status.Value <> "Archived", true)),
        "SortDate", SortOrder.Ascending,
        "ID", SortOrder.Ascending
    )
);
If(
    CountRows(colSorted) = 0,
    Set(varStatus, "No records found."),
    ForAll(
        Sequence(CountRows(colSorted)) As idx,
        With(
            { row: Last(FirstN(colSorted, idx.Value)) },
            Patch(DataSource, LookUp(DataSource, ID = row.ID), { Position: idx.Value })
        )
    )
)
```

For grouped rebuilds (per squad, per category):
```powerfx
ForAll(
    Distinct(colAll, Category.Value) As grp,
    With(
        { sorted: SortByColumns(Filter(colAll, Category.Value = grp.Value), "SortDate", SortOrder.Descending) },
        ForAll(
            Sequence(CountRows(sorted)) As idx,
            Patch(DataSource, LookUp(DataSource, ID = Last(FirstN(sorted, idx.Value)).ID), { GroupPos: idx.Value })
        )
    )
)
```

---

## Step 12 — Power Fx Gotchas (solo mode)

### Sort without AddColumns

```powerfx
// WRONG — type-check failure, button stops clicking silently
SortByColumns(AddColumns(Filter(...), "key", Col), "key", SortOrder.Ascending)

// CORRECT — sort directly on the column
SortByColumns(Filter(...), "ColName", SortOrder.Ascending, "SecondaryCol", SortOrder.Descending)
```

### LookUp(Source, true) — SharePoint 400

```powerfx
// WRONG — generates $filter=(true), SharePoint rejects it
LookUp(SortByColumns(Filter(...), "Created", ...), true)

// CORRECT
First(SortByColumns(Filter(...), "Created", SortOrder.Descending))
```

### Choice field null safety

```powerfx
// WRONG — fails when Status is null
Filter(DataSource, Status.Value <> "Archived")

// CORRECT
Filter(DataSource, IfError(Status.Value <> "Archived", true))
```

### Set variables before navigating

```powerfx
// WRONG — buttons on destination screen check varType but it may be blank
Navigate('Workflow Screen', ScreenTransition.Fade)

// CORRECT
Set(varType, Coalesce(varType, "Standard"));
Navigate('Workflow Screen', ScreenTransition.Fade)
```

### Timer rules

```powerfx
// WRONG — timer never fires
Visible: =false

// CORRECT — present but invisible
Visible: =true
Opacity: =0        // or X: =-9999

// WRONG — Start alone is unreliable
Start: =varDoWork

// CORRECT — Reset + Start pattern
Reset: =!varDoWork
Start: =varDoWork
```

Note: synchronous `OnSelect` blocks UI repaint — a progress banner will not appear during execution. The timer trick (button sets flag, timer does the work) is the correct approach. If timers are unreliable in the environment, put the work back in `OnSelect`. The data write is what matters.

### "The query is not valid" — SharePoint error checklist

1. Choice columns must be `Column.Value = "text"` not `Column = "text"`. Verify they are actually **Choice** type in SharePoint settings, not Single Line of Text.
2. Any blank numeric or choice cell causes this error. Open the list in grid view and fill missing values before testing.
3. A column referenced in a formula that does not exist on the SharePoint list causes this error. Check exact names — spelling, capitalization, and spaces all matter.
4. `LookUp(Source, true)` pattern — replace with `First(Filter(...))`.

---

## Step 13 — Debugging (solo mode)

When a button does nothing or data writes silently fail, ask the human to download a trace:
**Power Apps Studio → Advanced → Monitor → Download**

What to look for:

| Symptom | What the trace shows | Fix |
|---|---|---|
| Button does nothing | UserAction/Select fires but zero downstream events | AddColumns+SortByColumns type failure or high-ZIndex overlay intercepting clicks |
| Timer never fires | No timer events after button click | Timer is `Visible=false` or `Start` pattern unreliable |
| Bulk delete/update silent failure | Zero Remove or Patch network calls | Bulk form no-op — switch to ForAll+LookUp |
| SharePoint 400 error | OData query contains `$filter=(true)` | Replace `LookUp(Source, true)` with `First(Filter(...))` |
| Data missing on load | Row count in trace lower than expected | Delegation limit hit — set data row limit to 2000 in app settings |

---

## Quick Reference — Safe vs Broken Patterns

| Scenario | Broken | Safe |
|---|---|---|
| Delete SP rows | `Remove(Source, ThisRecord)` | `Remove(Source, LookUp(Source, ID = row.ID))` |
| Bulk delete | `Remove(Source, collection)` | Per-row ForAll + LookUp |
| Bulk update | `Patch(Source, collection, changes)` | Per-row ForAll + LookUp + Patch |
| Positional rebuild | `CountRows(Filter(...))` inside ForAll | `Sequence(N) As idx` + `Last(FirstN(col, idx.Value))` |
| Sort queue | `SortByColumns(AddColumns(Filter(...), "key", col), "key")` | `SortByColumns(Filter(...), "ColName", order)` |
| Last record | `LookUp(SortByColumns(Filter(...)), true)` | `First(SortByColumns(Filter(...)))` |
| Timer trigger | `Start: =varFlag` alone | `Reset: =!varFlag` + `Start: =varFlag` |
| Timer hidden | `Visible: =false` | `Opacity: =0` or `X: =-9999` |
| Choice filter | `Status.Value <> "Archived"` | `IfError(Status.Value <> "Archived", true)` |
| Navigate without state | `Navigate(Screen)` with blank vars | `Set(varType, Coalesce(...))` before `Navigate` |
