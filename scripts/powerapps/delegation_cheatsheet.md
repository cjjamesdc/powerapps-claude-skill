# SharePoint delegation cheatsheet

Delegation = "PA pushes the query to SharePoint" vs "PA pulls 500 rows and filters client-side."
Non-delegable predicates silently cap at the data row limit (default 500, max 2000) — your tally is wrong and you don't know it.

## SharePoint connector — delegable functions

| Delegable | Filter / Sort | Notes |
|---|---|---|
| ✅ | `=`, `<>`, `<`, `<=`, `>`, `>=` | Comparison operators |
| ✅ | `And`, `Or`, `Not` | Boolean combinators |
| ✅ | `StartsWith(field, text)` | But NOT `EndsWith` or `Contains` mid-string |
| ✅ | `In` (RHS literal collection) | Limited support — test |
| ✅ | `IsBlank` | Yes for most fields |
| ✅ | `Filter`, `Sort`, `SortByColumns`, `LookUp` | All delegable as outer functions |

## Non-delegable — these silently cap at the row limit

| ❌ | Why |
|---|---|
| `Search()` | Treats it as client-side text search |
| `EndsWith()` | Not supported by SP REST |
| `Mid()`, `Left()`, `Right()`, `Substitute()`, `Trim()` | String functions in a predicate |
| `Len()` in predicate | String function |
| `Today()`, `Now()` on the LHS | OK on RHS as a constant; not OK as a column expression |
| `IsBlank()` on Person, Lookup, Choice complex columns | Sometimes works, often doesn't — TEST |
| Math on the LHS (`field + 1 = x`) | Not delegable |
| Nested `LookUp()` inside a Filter | The inner LookUp may delegate; the outer is client-side |
| `CountRows(Filter(...))` | The Filter delegates, CountRows happens client-side after 500 rows are pulled |
| Aggregations (`Max`, `Min`, `Sum`, `Average`, `StdevP`, `VarP`) | NOT delegable on SP — bring back the rows and aggregate |
| `Distinct()` | NOT delegable — bring back all rows first |

## NZPP-specific delegation watchouts

These have bitten us before — verify behavior past 500 rows:

1. **Tally CountRows over Offer Log** — for any officer with >500 historical offers (unlikely now, but planning ahead), `CountRows(Filter('NZPP Offer Log', OfficerNameText = ...))` will under-count.
2. **Master roster Max** — `Max(Filter('NZPP Personnel', ...), MasterRosterPos)` is non-delegable. Personnel list is ~50 rows, so safe today. Past 2000, broken.
3. **Holdover-pool repair** — same Max pattern over filtered Personnel + Squad + Type. Safe at current scale.
4. **`!(Rank.Value = "Acting Sgt")`** in UCRO Call-Out tier 2 fallback — the `!` on a Choice can be flaky. Wrap in `IfError(... , true)` to default to "include them if reading fails."

## Settings to raise the cap

- App settings → Advanced → Data row limit for non-delegable queries: default 500, max **2000**.
- **Always raise to 2000** when shipping. Add to deploy checklist.

## How to test delegation in Studio

1. Edit a formula that uses a Filter on a SharePoint list.
2. Watch the formula bar for a **blue underline** with a warning triangle.
3. Hover → "Delegation warning: not delegable."
4. Fix by:
   - Replacing the non-delegable function (e.g. `Search` → `StartsWith`)
   - Pre-loading into a Collection at OnStart, then filtering the Collection (collections are always client-side, no cap)
   - Restructuring the list (e.g. add a computed Choice column that the predicate can hit)
