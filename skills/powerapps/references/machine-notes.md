# Machine Notes — pac CLI per machine

The skill itself is portable; only the pac / .NET setup differs per machine.
Always call `~/.dotnet/tools/pac` by full path — the Bash tool runs a
non-login shell that may not have `~/.dotnet/tools` on PATH.

## Why pac is pinned to 1.29.11 (all machines)

Verified 2026-05-28; CJ chose to stay on 1.29.11:
- 1.29.11 runs on .NET 8 OR 10 with zero config and uses the `.fx.yaml`
  format the toolkit is built around.
- The newer **2.7.4 is NOT broken** (earlier "2.x crashes on Mac" was wrong)
  but it *requires* .NET 10 and switches to `.pa.yaml` — churn we avoid.
- A bare `dotnet tool install Microsoft.PowerApps.CLI.Tool` grabs latest
  (2.x), which fails to install under a .NET 8 SDK with
  `DotnetToolSettings.xml was not found`. Always pin:

```bash
dotnet tool install --global Microsoft.PowerApps.CLI.Tool --version 1.29.11
```

## MacBook (Apple Silicon) — primary Power Apps machine

Fixed 2026-05-28: pac 1.29.11 installed persistently at `~/.dotnet/tools/pac`.
It targets `net6.0` with `rollForward: Major`, so it runs fine on the default
homebrew **.NET 10** host (no DOTNET_ROOT needed). .NET 8 at
`/usr/local/share/dotnet` is a fallback only.

- The old `/private/tmp/pac129/pac` path is **DEAD** — `/tmp` is wiped on
  reboot, which was the recurring "pac is gone" pain. Never install tools to /tmp.
- If installing pac 2.x ever becomes necessary, it must be installed with the
  .NET 10 `dotnet` and needs
  `DOTNET_ROOT=/opt/homebrew/Cellar/dotnet/<ver>/libexec`.

## CachyOS PC (Arch Linux)

Installed 2026-07-06:
- Official repo .NET SDK package: `dotnet-sdk 10.0.9.sdk109-1`
  (`dotnet --version` reports `10.0.109`).
- Power Platform CLI: `Microsoft.PowerApps.CLI.Tool` pinned at `1.29.11`,
  installed at `~/.dotnet/tools/pac`.
- fish has `~/.dotnet/tools` in `fish_user_paths`, but agents should still
  call `/home/cjjames/.dotnet/tools/pac` by full path in scripts.

Install recipe:

```bash
sudo pacman -S --needed dotnet-sdk        # or dotnet-sdk-8.0 if available
dotnet tool install --global Microsoft.PowerApps.CLI.Tool --version 1.29.11
# installs to ~/.dotnet/tools/pac, same path convention as the Mac
fish_add_path ~/.dotnet/tools
```

Note: pac on Linux is less exercised than on macOS/Windows; if
`pac canvas unpack` misbehaves here, the raw-zip workflow in
`build-workflows.md` is a full fallback that needs no pac at all.
