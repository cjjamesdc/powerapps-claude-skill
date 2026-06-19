# pac CLI compatibility notes (macOS)

## TL;DR

**Chosen version on macOS: `pac 1.29.11`** (installed at `~/.dotnet/tools/pac`; 1.29.10 also fine). It targets `net6.0` with roll-forward, so it runs on .NET 8 OR 10 with zero config, and produces the `.fx.yaml` format this toolkit is built around.

**Correction (verified 2026-05-28):** the 2.x line is **NOT broken on macOS** — 2.7.4 installs and runs fine on .NET 10. An *older* 2.x build had a `RuntimeBroker` startup crash; Microsoft fixed it. We stay on 1.29.x by choice (zero-config roll-forward + `.fx.yaml` toolkit alignment), not because 2.x crashes. 2.x caveats: it *requires* .NET 10 (run with `DOTNET_ROOT=/opt/homebrew/Cellar/dotnet/<ver>/libexec`) and uses `.pa.yaml`.

## If pac is missing or you want to reset to the chosen version

```bash
dotnet tool uninstall --global Microsoft.PowerApps.CLI.Tool 2>/dev/null
dotnet tool install --global Microsoft.PowerApps.CLI.Tool --version 1.29.11
~/.dotnet/tools/pac canvas help    # banner should show 1.29.11+g9e2b163
```

(Legacy note: an old 2.x build crashed with `System.NullReferenceException at Microsoft.Identity.Client.Platforms.Features.RuntimeBroker..ctor`. No longer reproduces on 2.7.4.)

## To avoid accidental upgrades off 1.29.x (churn, not breakage)

- `dotnet tool update --global Microsoft.PowerApps.CLI.Tool` — jumps to 2.x (needs DOTNET_ROOT→.NET 10 + switches to `.pa.yaml`).
- `curl ... power-platform-skills install.js | node` — may force-update pac.
- `brew install dotnet` (unpinned) — can trigger a pac auto-upgrade as a side effect.

## pac 1.x vs 2.x source-format incompatibility

| pac version | Unpack produces | Pack accepts |
|---|---|---|
| 1.29.10 | `Src/*.fx.yaml` + `Src/EditorState/*.editorstate.json` + `Other/Src/*.pa.yaml` | Same layout |
| 2.x | `Src/*.pa.yaml` with different layout | Same layout |

**Do not mix.** Sources unpacked with one version cannot be packed with the other → `JsonException: $.UsedTemplates`.

Our toolchain scripts (`pa_extract_formulas.py`, `pa_scan_risks.py`, `pa_list_controls.py`, etc.) target the `.fx.yaml` format produced by **pac 1.x**.

## Inspection trap: raw `unzip` ≠ `pac canvas unpack`

A `.msapp` file is a zip. You can extract it with `unzip` — but the resulting `Src/*.pa.yaml` files are an **incomplete intermediate**. The authoritative source-of-truth inside the `.msapp` is `Controls/*.json` (binary), which **only `pac canvas unpack` properly decodes** into readable `.fx.yaml`.

**Conclusions drawn from grep against raw-unzipped `.pa.yaml` can be wrong.** Controls that exist in `Controls/*.json` may be missing from the intermediate `.pa.yaml`. Always confirm with `pac canvas unpack` before declaring "this build is missing X."

(Real example: we spent hours on a false-negative "missing chip controls" diagnosis 2026-05-17 because we trusted raw-unzip grep. `pac canvas unpack` showed all 4 chips were present in the binary, just absent from the intermediate.)

## Coexistence with .NET 10 + Canvas Apps MCP

If you have brew's .NET 10 installed for the `canvas-apps` MCP plugin, you can still run pac 1.29.10 alongside:

- pac 1.29.10 runs on .NET 6/8 (system install at `/usr/local/share/dotnet`)
- Canvas Apps MCP needs .NET 10 (brew install at `/opt/homebrew/opt/dotnet`)
- Both can coexist — they live in different paths

The risk is `dotnet tool` commands defaulting to the newest runtime and pulling pac 2.x. Pin pac to 1.29.10 explicitly to avoid this.
