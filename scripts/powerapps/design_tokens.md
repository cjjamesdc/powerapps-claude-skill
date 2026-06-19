# NZPP design tokens

> Charles calls this palette **"zoo colors."** It is the SAME across every app — only how the colors are *applied/spread* changes per build. Reuse these exact hexes; don't invent new ones. The response-button status colors are fixed and must never be re-themed.

Single source of truth for the NZPP visual language. Reference these names when authoring App.OnStart palette vars, screen layout, or new controls. If you find yourself hardcoding a color or size in YAML — first check if there's a token for it.

## Color palette (light mode)

| Token | Hex | Use |
|---|---|---|
| `--green-sage` | `#6B8466` | Splash hero, desktop body bg |
| `--green-deep` | `#4A5F44` | Panel headers (desktop) |
| `--green-dark` | `#1E3D1A` | Splash hero darkest, button borders, dark green button text |
| `--green-accent` | `#2D5A27` | Primary CTA fill, active nav, selected row indicators |
| `--green-light` | `#EAF3DE` | Selected row bg, avatar fill, POS badge bg |
| `--green-border` | `#A8CC8C` | Selected border, splash "MOBILE" tag |
| `--tan` | `#D4B98A` | Secondary CTAs (desktop "View Offer Log") |
| `--tan-soft` | `#E8D9B6` | Tan-themed card bg |
| `--copper` | `#9C4F1D` | Burnt-copper labels (uppercase eyebrows, "Logged in as" name) |
| `--cream` | `#F5EFE0` | Off-white text on green, eyebrow chip bg |
| `--paper` | `#FAF6EC` | Body bg (docs) |
| `--ink` | `#1C1C1A` | Primary text |
| `--ink-soft` | `#4A4944` | Secondary text |
| `--muted` | `#7A7873` | Tertiary text / hints |
| `--rule` | `#C8BFA5` | Borders, dividers |

## Response button palette (status indicators — never re-theme)

| Response | Fill | Border | Text |
|---|---|---|---|
| Accept | `#EAF3DE` | `#A8CC8C` | `#2D5A27` |
| Decline | `#F5F5F4` | `#CCCBC6` | `#1C1C1A` |
| No Call Back | `#FDF3DC` | `#F5CC72` | `#7A4F0A` |
| No Show | `#FCEBEB` | `#F0AAAA` | `#8C1F1F` |
| Withdrawn | `#FDF3DC` | `#F5CC72` | `#7A4F0A` |
| Unavailable | `#F0EFEB` | `#CCCBC6` | `#6B6A65` |
| Forced | `#FCEBEB` | `#E07070` | `#6B1414` |

## Dark mode equivalents

Set inside the DarkToggle's OnSelect (or in App.OnStart if defaulting to dark). The structural roles map across modes.

| Light role | Dark hex |
|---|---|
| `varColorBg` | `#080E1E` |
| `varColorSurface` | `RGBA(15,30,75,0.94)` |
| `varColorBorder` | `RGBA(60,120,220,0.25)` |
| `varColorBorderMid` | `RGBA(60,120,220,0.45)` |
| `varColorTextPrimary` | `#C8E0FF` |
| `varColorTextSecond` | `#7AAAD8` |
| `varColorTextMuted` | `#4A7AAE` |
| `varColorAccent` | `#4A96E8` |
| `varColorNavy` | `#2A6DB5` |
| `varColorNavyDark` | `#1A5494` |
| `varColorHeroGlass` | `RGBA(20,55,135,0.92)` |

## Typography scale (Power Apps `Size` units, design canvas)

| Use | Size | Weight |
|---|---|---|
| Phone number (hero) | 28 | Bold |
| Candidate name, primary value | 24 | Semibold |
| Button primary label | 22 | Semibold |
| Pos badge number | 26 | Bold |
| Section header (uppercase eyebrow) | 17 | Semibold |
| Body / list row text | 19 | Regular |
| Sub-label, metadata | 13–14 | Regular |
| Tab bar label | 14 | Semibold |
| Pill / chip | 11–13 | Semibold |
| Helper text / hint | 11–12 | Regular |

**Minimum body size: 13.** Never go below.

## Spacing

| Token | Value | Use |
|---|---|---|
| Edge gutter | 16–32 | Margin from canvas left/right |
| Stack gap (between sections) | 16 | Vertical between major sections |
| Card padding | 14–20 | Inside cards / panels |
| Inter-button gap (in a row) | 8–12 | Between row siblings |
| Button row → next section | 24 | After a row of buttons |

## Touch targets

- Minimum tappable height: **56 design pt** for any button or chip.
- Primary CTA buttons: **64 design pt** tall.
- Tab bar: **64 pt** tall, **26 pt** icon, **14 pt** label.

## Canvas geometry (NZPP standard)

| Token | Value |
|---|---|
| Canvas width × height | 640 × 1136 (set in `CanvasManifest.json`) |
| Header background | Y=0, H=104 (Y=0–48 is iPhone Dynamic Island zone) |
| Header label Y | 60 (below Dynamic Island) |
| Bottom nav | Y=1016, H=64 (ends Y=1080 → 56pt bottom safe area for home indicator) |
| Save & Advance pinned | Y=944, H=64 |
| Top safe-area buffer | 56 design pt |
| Bottom safe-area buffer | 56 design pt |

## Radius

| Use | Radius |
|---|---|
| Sharp card | 8 |
| Default card | 10–12 |
| Standard button | 10 |
| Chip / pill | 17 (half of H=34) |
| Big pill (circle) | 32 (half of H=64) |
| Avatar (circle) | half of W/H |
| Card top only (splash sign-in card) | 24 (top corners) |

## Naming conventions

Control name prefixes (must stay globally unique across screens, per PA3008):

| Prefix | Screen |
|---|---|
| `ls_` | Login / splash |
| `of_` | Offer |
| `rs_` | Roster |
| `tl_` | Tally |
| `se_` | Session |
| `ad_` / `ars_` | Admin / Admin Reset |
| `wf_` / `ol_` | Workflow / Offer Log (desktop) |
| `*_nav_*` | Bottom nav across screens |
