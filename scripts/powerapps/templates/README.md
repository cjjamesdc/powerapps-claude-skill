# NZPP starter templates

Drop these into a fresh `pac canvas` source dir as your starting point for a novel app.

## Files

- `App.fx.yaml` — pre-wired palette (light mode complete), session-state vars, all response button colors. Ready for dark mode injection.
- `CanvasManifest.json` — phone portrait, 640×1136, scale-to-fit, locked orientation.

## Bootstrap a new app

```bash
# 1. Use the bootstrap script (does this for you):
~/.claude/scripts/powerapps/pa_init_app.sh MyNewApp /path/to/MyNewApp_v1.msapp

# Or manually:
# 1. Make a working dir
mkdir -p /tmp/myapp/Src /tmp/myapp/Other
# 2. Copy templates
cp ~/.claude/scripts/powerapps/templates/App.fx.yaml /tmp/myapp/Src/
cp ~/.claude/scripts/powerapps/templates/CanvasManifest.json /tmp/myapp/
# 3. Scaffold your first screen
~/.claude/scripts/powerapps/pa_scaffold_screen.py LoginScreen ls > /tmp/myapp/Src/LoginScreen.fx.yaml
# 4. Pack
~/.claude/scripts/powerapps/pa_pack.sh /tmp/myapp /path/to/MyNewApp_v1.msapp
```

## Next steps after bootstrap

1. **Wire SharePoint connections** in Studio (PA can't add data sources from CLI alone).
2. **Replace the placeholder Login body** with the splash hero pattern (see `LoginScreen.fx.yaml` in NZPP_OT_Mobile for the reference implementation).
3. **Add real screens** with `pa_scaffold_screen.py <Name> <prefix>` and iterate.
4. **Bootstrap dark mode** by copying the DarkToggle button from any existing NZPP screen.
