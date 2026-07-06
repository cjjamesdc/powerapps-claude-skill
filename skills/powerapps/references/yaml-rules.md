# YAML Structure Rules (pac source-format workflow only)

**Which workflow this applies to:** editing `Src/*.fx.yaml` files *after*
`pac canvas unpack` and *before* `pac canvas pack`. In that round-trip, your
YAML edits DO take effect — that's pac's source format. These rules prevent
PA3003 parse errors there.

**The extension is the tell — two representations, two extensions:**
- `Src/*.fx.yaml` ← produced by `pac canvas unpack`. Editable; `pac canvas pack` honors your edits.
- `Src/*.pa.yaml` ← what's *inside* a raw `.msapp` zip (alongside
  `Controls/*.json`). Read-only viewing representation; editing it and
  re-zipping does NOTHING. For the raw-zip workflow you must edit
  `Controls/*.json` — full detail in `build-workflows.md`.

**Pick one workflow per build and don't mix them:**
pac-unpack → edit-`.fx.yaml` → pac-pack, OR unzip → edit-`Controls/*.json` → rezip.

## Rules that cause PA3003 or silent display failures when violated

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

**Control names must be globally unique across all screens.** Use screen
prefixes: `ofs_`, `wf_`, `rs_`, `ol_`, `tl_`, `ad_`, `ars_`

**Plain ASCII only in text literals.** No em dashes (`—`), smart quotes, or
curly apostrophes. They break YAML parsing or display as boxes.
