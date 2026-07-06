# SharePoint Write Patterns & Power Fx Gotchas

## The rule: per-row ForAll + LookUp. Always.

Bulk `Remove` and bulk `Patch` silently no-op on SharePoint. So does
`Remove(Source, ThisRecord)` — `ThisRecord` is the local collection row, not
the SharePoint record.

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

One HTTP call per row. ~2–5 rows/second on SharePoint. For 25 records expect
30–60 seconds. That is normal.

## Ordered rebuild — Sequence + positional indexing

Never use `CountRows(Filter(...))` inside a rebuild loop. Column names inside
a nested Filter resolve to the wrong scope at runtime.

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

## Power Fx gotchas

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

Note: synchronous `OnSelect` blocks UI repaint — a progress banner will not
appear during execution. The timer trick (button sets flag, timer does the
work) is the correct approach. If timers are unreliable in the environment,
put the work back in `OnSelect`. The data write is what matters.

### "The query is not valid" — SharePoint error checklist

1. Choice columns must be `Column.Value = "text"` not `Column = "text"`.
   Verify they are actually **Choice** type in SharePoint settings, not
   Single Line of Text.
2. Any blank numeric or choice cell causes this error. Open the list in grid
   view and fill missing values before testing.
3. A column referenced in a formula that does not exist on the SharePoint list
   causes this error. Check exact names — spelling, capitalization, spaces.
4. `LookUp(Source, true)` pattern — replace with `First(Filter(...))`.
