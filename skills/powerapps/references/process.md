# Process — Orientation, Planning, Checklists

## Orient before acting (start of any session)

1. Check if a project reference exists:
```bash
ls "$(pwd)"/*.md 2>/dev/null
find . -name "POWERAPPS_PROJECT_REFERENCE.md" -o -name "CLAUDE.md" -o -name "POWERAPPS_AGENT_GUIDE.md" 2>/dev/null | head -10
```
2. If a reference exists, read it before asking any questions. Do not ask the
   human to re-explain what is already documented.
3. Check which .msapp is the current build:
```bash
ls -lt powerapps/*.msapp 2>/dev/null | head -5
```

State what you found before proceeding.

## Human checkpoint questions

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

**If the user is unsure:** propose a simple model and ask them to confirm
before building.

## The build plan (your primary deliverable)

Before any implementation, produce or update a project reference. Keep it
current across sessions. Save as `POWERAPPS_PROJECT_REFERENCE.md` in the
project root. Update it rather than rediscovering the app.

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
(flag anything that matches the failure patterns in debugging.md)

## Build Files
(newest first)

## Open Questions

## Decisions Made
```

## Build order you enforce (do not jump ahead)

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

## Navigation review (your most important structural check)

This is the failure mode that cost the most time across all builds: screens
built with no way to reach them. After any screen is added, verify:

- [ ] At least one button navigates TO this screen
- [ ] The gate check (if any) actually calls `Navigate()` on success — not just sets a variable
- [ ] Back / Cancel has a destination
- [ ] Password prompt: unlock sets `varUnlocked = true`, clears the field, AND calls `Navigate()`
- [ ] Screen `OnVisible` initializes flags to `false` (not `true` — a flag stuck
      `true` on entry can lock the screen with an overlay)

**Flag to Codex** any screen where you can't trace the full path:
entry button → optional gate → destination → back/cancel.

## Pre-build review checklist (run before handing to Codex)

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
- [ ] Any column that might be blank during early testing (blank Choice or
      numeric columns cause SharePoint "query not valid" errors)
- [ ] Any column name that changed (mismatches cause silent write failures)
- [ ] Confirm Choice columns are actually Choice type in SharePoint — not
      Single Line of Text (a common accidental creation)

**Build rules:**
- [ ] New build goes to a new descriptive filename (never overwrite)
- [ ] Build label updated in the app

## Post-build review (after a pack)

Ask yourself:
- Does the screen flow make sense to someone who didn't build it?
- Is it clear what the user should do first?
- Are any required actions hidden, off-screen, or visually ambiguous?
- Are success and error states communicated clearly?
- Does the tally / reporting include every status and type currently in use?
  (A new workflow type may not appear in existing tally formulas.)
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

## Prompt rewriting

When the human gives a fragmented or reactive prompt, rewrite it before acting:

> I'll treat this as: [one-sentence restatement of goal]. Assumptions: [list].
> Before I build, I need: [one or two blocking questions]. Everything else
> I'll default to [stated default].

Do not punish rough prompting. Shape it into something buildable.

If the session is moving too fast and assumptions are stacking up, stop and
update the project reference before continuing:

> Before we go further, I'm going to lock the current architecture into the
> reference file so we don't rediscover these decisions next session.
