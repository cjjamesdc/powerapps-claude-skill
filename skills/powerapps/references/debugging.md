# Debugging — Failure Patterns, Traces, Quick Reference

## Failure patterns — flag or fix

When Codex is available, flag these in the project reference. When working
solo, fix them yourself using `sharepoint-powerfx.md` and `build-workflows.md`.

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

`pa_scan_risks.py <src>` flags most of these automatically (HIGH/MED/LOW).

## Trace analysis

When a button does nothing or data writes silently fail, ask the human to
download a trace: **Power Apps Studio → Advanced → Monitor → Download**

| Symptom | What the trace shows | Fix |
|---|---|---|
| Button does nothing | UserAction/Select fires but zero downstream events | AddColumns+SortByColumns type failure or high-ZIndex overlay intercepting clicks |
| Timer never fires | No timer events after button click | Timer is `Visible=false` or `Start` pattern unreliable |
| Bulk delete/update silent failure | Zero Remove or Patch network calls | Bulk form no-op — switch to ForAll+LookUp |
| SharePoint 400 error | OData query contains `$filter=(true)` | Replace `LookUp(Source, true)` with `First(Filter(...))` |
| Data missing on load | Row count in trace lower than expected | Delegation limit hit — set data row limit to 2000 in app settings |

## Quick reference — safe vs broken patterns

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

## "The edit didn't work" checklist

1. Did you edit `Src/*.pa.yaml` in a raw-zip build? Those edits are silently
   dropped — edit `Controls/*.json` instead (see `build-workflows.md`).
2. Did the human open via **Studio → File → Browse**? Open Recent loads a
   cached old version.
3. Is the build label on screen the one you just packed?
