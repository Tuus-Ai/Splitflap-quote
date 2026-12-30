# Full feature guide

[← Back to README](../../README.md) · [简体中文](features.zh-CN.md)

Splitflap-quote is a small Windows desktop widget that only displays market data: it pins one stock or index to a corner of the desktop and flips its price like an airport split-flap board. **Read-only quotes — no stock picks, no forecasts, no return promises.** An optional Clawd desktop pet is included (off by default).

---

## 1. Window modes

- **Full card**: top search box, name and symbol, market status capsule (`LIVE` / `BREAK` / `CLOSED` / `PRE` / `AH` + session + countdown to open / close), split-flap price, change % + change amount, previous close / open / high / low, period switch, chart, 3-row watchlist, footer (turnover / turnover rate / volume ratio).
- **Mini ticket**: drag the card to the **top edge** of the screen and release → it collapses into a top crop of the same render (same width, height collapsed); drag horizontally along the top edge, click to expand. Left / right edges do not snap.
- **System tray**: drag to the bottom edge or click outside the window → minimizes to a tray icon whose tooltip shows name + price + change + change %; left-click restores, right-click opens the menu (restore / quit).
- **Single instance**: launching again brings the existing window to the front; supports `--symbol` and `--watchlist`.

## 2. Price display

- Split-flap digits, red up / green down, decimals shown in a dimmer shade of the same colour.
- One decimal rule everywhere: **ETF 3, index 2, A-share 2, HK 3** (preferring the feed's own precision) for the main price, previous close / open / high / low, average price, crosshair bubble and watchlist; change % is always 2 decimals.
- Currency unit tag: index `POINT`, A-share `CNY`, HK `HKD`, US `USD`.

## 3. Quotes and charts

- **Data sources**: public Sina / Tencent endpoints (quotes, intraday, K-lines), refreshed every 15 seconds.
- **Five periods**: intraday / 5-day / daily / weekly / monthly K; mouse wheel changes the bar count (20–300); the last chosen period is remembered.
- **Moving averages**: daily and above overlay MA 5 / 20 / 60 (blue / orange / purple) with a legend top-left.
- **Intraday**: VWAP average line + average price label; day high / low always shown at the bottom.
- **Crosshair**: hover the chart for a crosshair with time / price bubble.
- **Trend overlay** (right-click → Trend overlay, three switches, computed locally):
  - `Show trend signal` (on by default): adaptive filter trend line (dashed) + BUY / SELL tags on flips; per-period defaults (daily 12/2.0, weekly 16/2.5, monthly 12/1.8); anti-collision and legend avoidance.
  - `Trend ribbon` (off by default): gradient area between 14 ALMA envelopes, purple-blue up / green down; hides MAs and uses ALMA instead while enabled.
  - `ALMA averages` (replaces MA while the ribbon is on): ALMA Medium 32, plus ALMA Long 128 on weekly / monthly when enough data exists.
  - Signals are confirmed on close (the last unfinished bar draws no signal). **Indicator demo only, not investment advice.**

## 4. Search and watchlist

- **Search**: double-click the top box; matches names and symbols (`平安` / `601933` / `sz000001`); live candidates, ↑ / ↓ to pick, Enter to switch, Esc to close.
- **Watchlist**: 3 visible rows, up to 20 stored; each row shows name + symbol + price + change + change % (live); mouse wheel or ↑ / ↓ to page; click to switch; right-click to add / remove the current symbol.
- Stored at `%LOCALAPPDATA%\Splitflap-quote\watchlist.json` (older locations migrate automatically); right-click "Edit watchlist.json" opens it in the system editor, "Reload watchlist" applies without restarting.
- Non-`LIVE` symbols are dimmed; hints appear when full or already listed.

## 5. Multi-market

| Market | Format | Example |
|---|---|---|
| Shanghai | `sh` + 6 digits | `sh600519` |
| Shenzhen | `sz` + 6 digits | `sz000001` |
| Hong Kong | `hk` + 5 digits | `hk01810` |
| US | `us` + symbol | `usAAPL.OQ` / `usIXIC` |

- Stocks / ETFs / indices all supported; search by name when unsure of the code.
- **Sessions**: A-share (pre-open … closed / holiday), HK (incl. after-hours), US (ET with DST); status and countdown recalibrate every 15s and refresh quotes across sessions.
- **Holidays**: A-share fetched from timor.tech, HK from the 1823 public holiday JSON, US computed locally from NYSE rules (incl. weekend observance); cached in `%LOCALAPPDATA%\Splitflap-quote\holidays-cache.json` (current + next year, no refetch within 24h, falls back to cache offline); countdown skips weekends and holidays. No half-day / ad-hoc closures or exchange notices.

## 6. Appearance

- **Light / dark theme**: one click in the right-click menu; watchlist, search and tray follow.
- **Christmas skin** (right-click → Skin → Christmas): pine green + warm gold + cream palette (up / down colours unchanged); ticket-notch edges, small tree, reindeer LIVE dot, warm gold flap lines, tilted Santa hat (bare-eye 3D), mini capsule and tray follow; snowfall off by default.
- Skin and snowfall are stored in `%LOCALAPPDATA%\Splitflap-quote\settings.json`.

## 7. Interaction overview

| State | Action | Result |
|---|---|---|
| Full card | click anywhere outside | minimize to tray |
| | drag to the top edge | collapse into mini ticket |
| | drag to the bottom edge | minimize to tray |
| Mini ticket | click outside | ignored |
| | click the ticket | expand to the full card |
| | drag along the top edge | slide |
| Tray | left-click / double-click icon | restore |
| | right-click | menu (restore / quit) |
| | launch the exe again | single instance restores the window |

Also: drag the card to move · double-click search to switch symbol · click a period button · wheel to zoom the chart · wheel / ↑↓ in the watchlist · click a watchlist row · right-click menu (light/dark, add/remove watchlist, edit / reload watchlist, trend overlay, skin, pet, minimize to tray, quit).

## 8. Desktop pet (optional, off by default)

A standalone Electron sub-app (`pet-electron/`): the Python main app only emits events and pushes menu settings; the state machine, dual window, dragging, mini mode, eyes, bubble, sleep, DND, dizzy, position memory, meeting mode, HTTP hook and theme all live in Electron. With it off the app behaves exactly as before.

- **State machine**: priority `error > approval > success > working > editing > thinking > idle > sleeping`; minimum display times error 5s / approval 4s / success 3s / working·editing·thinking 1s / idle·sleeping 0.5s; market events map to thinking / idle / working / approval / error / success / editing / sleeping.
- **Sleep sequence**: idle 60s → yawn 3s → doze 20s → collapse 1.5s → sleeping; click / press-to-drag / non-DND event wakes it with wake 1.5s; asleep ignores mouse activity. Market close (`market.state` CLOSED) goes straight to sleeping.
- **DND (do not disturb)**: skips yawn / dozing, sleeps immediately and blocks events; turning it off plays wake. **Meeting mode**: hides for 30 min / 1 / 2 h, hides and silences; ending early restores it and makes it clickable / draggable again.
- **Interaction**: click / three-click annoyed / double-click question mark / drag with squint face (anchor lock, no clamp mid-drag, clamped to the primary workArea on release) / 5 turns in 3s → dizzy 5.5s / idle random animations (look / bubble / reading) / eye tracking.
- **Bubble**: click to show, 📌 pins, hides after 4s; brief 248px / detailed 320px / off; important alerts auto-pop for 6s; fixed width, ellipsis on overflow.
- **Mini / edge snapping**: crabwalk to the nearest edge → parabola jump → mini-enter → parked mini-idle; drag-to-edge snaps at 25% off-screen; click the parked pet to jump back out; the left side is mirrored; at rest eyes look inward, while sliding they look along the movement, after peeking / expanding they follow the mouse; asleep keeps mini-sleep with no wave or peek.
- **Position memory**: `pet.pet_pos`, restored on start and clamped into the primary workArea. Primary screen only.
- **Local HTTP hook** (optional, off by default): with `pet.hook_port` > 0, `POST 127.0.0.1:<port>/state` with one event JSON drives the pet; full state machine (animation + bubble + auto-pop), subject to priority / durations / DND / meeting, bubble falls back to `message` without `data`; no authentication, loopback only.
- **Themes and extensions**: `pet-electron/theme/theme.json` + `pet-electron/assets/<theme>/` (`*.svg`, `mini/*.svg`, `accessories/`); swapping a theme = swapping folder + config, no code changes; external themes via `pet.theme_dir` (restart to apply); the `accessories` layer is reserved (empty in v1).
- **Dev mode**: `cd pet-electron && npm install` (Electron binary via `ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/`).

GIFs and theme field docs are in the [README pet section](../../README.md#desktop-pet-optional).

## 9. Settings and file locations

| File | Location |
|---|---|
| Settings (`pet` / skin / snowfall etc.) | `%LOCALAPPDATA%\Splitflap-quote\settings.json` |
| Watchlist | `%LOCALAPPDATA%\Splitflap-quote\watchlist.json` |
| Holiday cache | `%LOCALAPPDATA%\Splitflap-quote\holidays-cache.json` |

## 10. Running and packaging

- Release: Windows 10 / 11 (64-bit); download `Splitflap-quoteV2.0.exe` + `pet-electron.zip` (extract next to the exe) from Releases; the pet needs the `pet-electron/` folder beside the exe.
- From source: `pip install -r requirements.txt`; `python splitflap_quote.py [--symbol sh600519] [--watchlist ...] [--debug] [--dump-render out.png]`.
- Build: `powershell -ExecutionPolicy Bypass -File .\build.ps1` (PyInstaller exe + Electron pet copied to `dist\pet-electron\`).

## 11. Known limitations

- Windows only (Win32 APIs, tkinter, Windows font paths).
- The exe is unsigned; SmartScreen asks for "Run anyway" on first launch.
- US 5-day intraday is 5-minute granularity only; no US pre / post-market intraday.
- Market status does not cover half-day sessions, ad-hoc closures or exchange notices.
- Pet: primary screen only; theme changes need a pet restart; bubble width / lines are CSS-controlled; the HTTP hook has no authentication; the packaged build only gets launch / exit + hook smoke tests.
- Trend signals and change figures are market display only, not investment advice.
