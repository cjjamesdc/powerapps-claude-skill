# Power Fx cheatsheet

Quick reference for the patterns I reach for most. Bias toward what's caused regressions, not just what's syntactically valid.

## Variables

```powerapps
// Global (app-wide)
Set(varX, value);
UpdateContext({ ctxX: value });   // screen-local

// Collection
ClearCollect(colItems, source);
Collect(colItems, record);
Clear(colItems);

// IMPORTANT: variables don't auto-recompute. If varA depends on varB,
// you must re-Set varA whenever varB changes.
```

## Conditionals

```powerapps
If(predicate, then_branch, else_branch)
If(p1, a, p2, b, p3, c, default)      // multi-clause
Switch(varOTType,
    "Scheduled",      doScheduled(),
    "Officer Holdover", doHoldover(),
    defaultBranch()
)

// Power Fx has NO early return. To "guard" a side-effect chain:
Set(varAbort, predicate);
If(varAbort, do_warning());
If(!varAbort, do_real_work());
// (semicolons do NOT short-circuit)
```

## SharePoint Patch shapes

```powerapps
// Choice column: ALWAYS pass the { Value: "..." } record
Patch('NZPP Personnel', LookUp(..., ID = x.ID), {
    Status: { Value: "Active" },
    Type:   { Value: "Officer" }
});

// Lookup column
Patch(list, record, {
    LookupCol: { Id: 7, Value: "DisplayText" }
});

// Person column
Patch(list, record, {
    PersonCol: {
        '@odata.type': "#Microsoft.Azure.Connectors.SharePoint.SPListExpandedUser",
        Claims: "i:0#.f|membership|" & user.Email,
        Department: "",
        DisplayName: user.DisplayName,
        Email: user.Email,
        JobTitle: "",
        Picture: ""
    }
});

// Wrap EVERY Patch in IfError + Notify
IfError(
    Patch(list, defaults, { ... }),
    Notify("Save failed: " & FirstError.Message, NotificationType.Error, 10000)
);
```

## LookUp / Filter / Sort

```powerapps
LookUp(list, predicate)               // first match
LookUp(list, predicate, fieldExpr)    // first match, return field

Filter(list, p1, p2, p3)              // AND multiple predicates
SortByColumns(coll, "ColName", SortOrder.Ascending, "Col2", SortOrder.Descending)
Sort(coll, ColName, SortOrder.Ascending)   // single key

// In SharePoint formulas, wrap fragile reads in IfError so a NULL
// doesn't blow up the whole expression:
Filter('NZPP Personnel',
    IfError(Status.Value = "Active", true),
    IfError(Type.Value = "Officer", true),
    IfError(Squad.Value = varSquadFilter, true))
```

## ForAll patterns

```powerapps
// Per-row Patch (safe pattern for SharePoint — bulk Patch silently fails)
ForAll(colToUpdate As Row,
    Patch('NZPP Personnel',
        LookUp('NZPP Personnel', ID = Row.ID),
        { MasterRosterPos: Row.NewPos }
    )
)

// Avoid: implicit "ThisRecord" inside nested Filter — name the row with As
```

## Notify / banners

```powerapps
Notify("Success", NotificationType.Success, 2000);
Notify("Heads up", NotificationType.Warning, 4000);
Notify("Failed: " & msg, NotificationType.Error, 10000);
Notify("Info", NotificationType.Information, 2000);

// In-screen banner pattern (preferred for validation):
// Bind a label's X to: If(condition, 32, -9999)
// Set(varSaveMessage, "..."); displays it via the Text binding
```

## Color helpers

```powerapps
ColorValue("#2D5A27")            // hex string → color
RGBA(45, 90, 39, 1)              // r,g,b,a — preferred inside inline If()
ColorFade(varColorNavy, 22%)     // +22% lightness
ColorFade(varColorNavy, -10%)    // -10% (darker)

// PAC TRAP: ColorValue("#xxx") inside an inline If() on a property line
// crashes pac canvas pack with PA3003. Use RGBA in that context.
```

## Text / time formatting

```powerapps
Text(Now(), "yyyy-mm-dd hh:mm")
Text(Now(), "[$-en-US]hhmm")    // 0700, 1500 — for shift time strings
Text(date, "ddd m/d")            // Fri 5/15
Text(num, "0000")                // zero-pad
Concatenate(a, " - ", b)         // join
Coalesce(a, b, c)                // first non-blank
```

## Display mode pattern (preferred — tappable + validate, not silent disable)

```powerapps
// On the button:
DisplayMode: =DisplayMode.Edit       // always enabled

// In OnSelect:
=Set(varAbort, isInvalid);
If(varAbort,
    Set(varSaveMessage, missingFieldsList());
    Notify(varSaveMessage, NotificationType.Warning, 4000)
);
If(!varAbort,
    <do the work>
)
```

## Common pitfalls

| Pitfall | Fix |
|---|---|
| `If(condition, then); Set(...)` runs both branches and the next stmt | Use guard var pattern above |
| `RemoveIf(SharePointList, ...)` silently no-ops past delegation | `ForAll(toRemove As X, Remove(list, LookUp(list, ID = X.ID)))` |
| Timer with `Visible = false` never fires `OnTimerEnd` | Hide via X = -9999 or transparent fill |
| Choice/Person field write fails | Pass the `{ Value: ... }` (or full Person) record shape |
| `varX` undefined squiggles in Studio design view | Right-click App → Run OnStart, or hit Play once |
| Hardcoded choice strings drift from list | Bind dropdowns to `Choices('List'.Field)` |
| `Patch(list, LookUp(list, NameText = ...))` fragile | LookUp on `ID` (stable) not display text |
| ForAll inner Filter sees outer `ThisRecord` | Use `As X` to name the iteration variable |
