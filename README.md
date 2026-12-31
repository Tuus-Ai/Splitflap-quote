<p align="center">
  <img src="assets/hero.png" width="880" alt="Splitflap-quote: a split-flap price display pinned to the corner of a Windows desktop">
</p>

<h1 align="center">Splitflap-quote</h1>

<p align="center">
  <em>A small Windows desktop widget that pins quotes to the corner of your screen.</em>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> | <b>English</b>
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/Tuus-Ai/Splitflap-quote?style=flat-square&color=111111&label=stars" alt="Stars">
  <img src="https://img.shields.io/github/v/release/Tuus-Ai/Splitflap-quote?style=flat-square&color=111111&label=release" alt="Release">
  <img src="https://img.shields.io/badge/platform-Windows-111111?style=flat-square" alt="Windows">
  <img src="https://img.shields.io/badge/python-3.13-111111?style=flat-square" alt="Python 3.13">
  <img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT license">
</p>

<p align="center">
  <a href="https://tuus-ai.github.io/Splitflap-quote/" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/Website-Splitflap--quote-2F855A?style=flat-square&logo=githubpages&logoColor=white" alt="Website">
  </a>
  <a href="https://www.xiaohongshu.com/search_result?keyword=Tuus" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/%E5%B0%8F%E7%BA%A2%E4%B9%A6-Tuus-FF2442?style=flat-square" alt="Xiaohongshu Tuus">
  </a>
  <a href="https://dev.to/tuusai/i-built-a-split-flap-stock-ticker-that-lives-in-the-corner-of-my-windows-desktop-1da" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/DEV.to-Article-0A0A0A?style=flat-square&logo=devdotto&logoColor=white" alt="DEV.to article">
  </a>
</p>

> **This tool only displays market data and does not provide any investment advice.** Data comes from public endpoints and may be delayed; use exchange or broker data for official prices.

> **v2.0 highlights**
>
> - **Christmas skin** (right-click → Skin → Christmas): pine green + warm gold + cream, **up/down colors unchanged**; small tree, 3D Santa hat, reindeer `LIVE` dot; snowfall off by default. See [Christmas skin (optional)](#christmas-skin-optional).
> - **Trend overlay** (right-click → Trend overlay): `Show trend signal` (BUY / SELL with per-period presets) and `Trend ribbon` (off by default, replaces MA with ALMA). See [Trend overlay (trend signal)](#trend-overlay-trend-signal).
> - Each watchlist row shows **live price / change / change %**; the intraday chart has a **VWAP** line; the watchlist lives at `%LOCALAPPDATA%\Splitflap-quote\watchlist.json` (survives updates); decimals follow the instrument (ETF 3 / index 2 / A-share 2 / HK 3).

---

## Quick start

[**Download the latest release**](https://github.com/Tuus-Ai/Splitflap-quote/releases/latest) → put **both** attachments in the **same folder**:

- `Splitflap-quoteV2.0.exe` (about 31 MB) — the main app, double-click to run
- `Splitflap-quote-pet-electron-v2.1.0-pet.zip` → extract to a `pet-electron/` folder (**the pet needs it**; without it the pet cannot start)

No Python needed. **The pet is off by default**: open the app, right-click the card → 桌宠 → tick 「桌宠模块」.

Requirements: **Windows 10 / 11** (64-bit).

> **The first launch shows a SmartScreen "unknown publisher" warning** — the exe is not code-signed (personal project), choose **More info → Run anyway**.

> **Pet not showing up?** Usually the `pet-electron` folder is missing, 桌宠模块 is not ticked, or 显示桌宠 got clicked off (it is a checkbox, ticked by default). The right-click → 桌宠 menu then shows a **「⚠ 桌宠没启动…」/「⚠ 桌宠被藏起来了…」** diagnostic entry that explains why and offers a one-click restore + recenter.

<details>
<summary><b>Pet not visible / won't start — troubleshooting</b></summary>

1. **Run the diagnostic**: right-click the card → 桌宠 →「⚠ 桌宠没启动… / ⚠ 桌宠被藏起来了…」 lists the reason (missing folder / show unchecked / meeting mode / off-screen position / missing assets) and offers a one-click restore + recenter.
2. **Read the log**: `%LOCALAPPDATA%\Splitflap-quote\pet.log` (rewritten every pet start). Its first lines are a self-check: window position/size, visible, opaque fallback, screen workArea and DPI scale, display count, IPC port and whether it connected, assets directory existence. Exceptions are written here too — nothing fails silently.
3. **Reset position memory**: delete the `pet.pet_pos` entry (or the whole `pet` block) in `%LOCALAPPDATA%\Splitflap-quote\settings.json`. Invalid / off-screen saved positions are also reset to the center automatically.
4. **Start with `--debug`**: `Splitflap-quoteV2.0.exe --debug` (from source: `python splitflap_quote.py --debug`) turns on the pet's `--trace`, writing renderer logs to `%TEMP%\pet_electron.log`.
5. **Safe mode (opaque window)**: if the GPU/driver doesn't support per-pixel transparent windows, right-click → 桌宠 →「安全模式（不透明窗口）」 (or `"safe_window": true` in `settings.json`, or env `PET_SAFE_WINDOW=1`) — the pet then renders in an opaque dark box.
6. **Automatic fallback / compat ladder**: a crashed renderer reloads → recreates without the renderer sandbox → switches to the opaque window with a notice; if it still fails, `%LOCALAPPDATA%\Splitflap-quote\pet.ladder` is written to escalate the compat level (`--no-sandbox`, normal GPU flags, `--disable-gpu-sandbox`, … retried step by step), all logged to `pet.log` — never just a process with no window. Delete `pet.ladder` (or use the diagnose restore) to return to the normal level.
7. **Antivirus / permissions**: whitelist the `pet-electron` folder (some suites block child processes or layered windows); after closing the pet delete `%LOCALAPPDATA%\Splitflap-quote\pet.port` (stale port file) and re-extract `pet-electron.zip` next to the exe.
8. **Multi-monitor / scaling**: the pet uses the primary display workArea only; 125% / 150% scaling is supported (all coordinates are DIP). Out-of-bounds positions are pulled into the primary screen and reset.

</details>

---

## Features

- **Split-flap prices**: A-shares / Hong Kong / US, red up / green down, one decimal and currency rule
- **Five periods + charts**: intraday / 5-day / daily / weekly / monthly K; MA 5 / 20 / 60, VWAP line, crosshair, trend overlay (trend signal / ALMA ribbon)
- **Search and watchlist**: switch symbols by name or code; up to 20 watchlist entries with live price / change / change %
- **Multi-market**: trading sessions and countdown, automatic holiday calendar, volume ratio; light / dark theme, Christmas skin
- **Window modes**: snap to the top edge as a mini ticket, drag down to minimize to tray, single instance
- **Optional desktop pet (off by default)**: a Clawd that changes state with the market — draggable, mini mode, sleep / DND / meeting, bubble, theme and accessory interface, local HTTP hook
- **Read-only**: data from public endpoints; no stock picks, forecasts or return promises

Full feature guide: [docs/guides/features.md](docs/guides/features.md)

---

## Split-flap price display

<p align="center">
  <img src="assets/hero.png" width="880" alt="The price is not plain digits but split-flap cells: one digit per cell with a seam in the middle, like an airport boarding pass">
</p>

The price is not plain digits, it is a split-flap board — one digit per cell with a horizontal seam, like an airport boarding pass.

Red up, green down. Decimal digits use a weaker tone of the same color, so you can see at a glance where the precision ends.

Every price display follows one decimal rule (**ETF 3 digits, indices 2, A-share 2, HK 3**; the raw decimals from the quote endpoint take priority, with a per-instrument fallback): main price, previous close / open / high / low, the intraday average price and the `avg` label in the top-right corner, the `max` / `min` line at the bottom, the crosshair tooltip, and the price and change in the watchlist all keep the same precision. Percentages stay at 2 digits.

Price units are labelled automatically: `POINT` for indices, `CNY` for A-shares, `HKD` for Hong Kong stocks, `USD` for US stocks.

---

## The full card

<p align="center">
  <img src="assets/card-dark.png" width="420" alt="Expanded card: search bar, name and code, split-flap price, percentage and change, previous close / open / high / low, period switch, intraday chart, watchlist">
</p>

One window covers one symbol: name, code, status (`LIVE` / `BREAK` / `CLOSED` / `PRE` / `AH`), the market and trading session it belongs to, a countdown to the next open or close, the split-flap price, percentage plus change amount, previous close / open / high / low, period switch, chart and watchlist.

### Light theme

<p align="center">
  <img src="assets/card-light.png" width="420" alt="Light theme: switch from the right-click menu; watchlist, search and tray follow">
</p>

Switch between light and dark from the right-click menu. Dark for night, light for a projector.

---

## Search

<p align="center">
  <img src="assets/search.png" width="420" alt="Type in the top bar to search: names or codes both work; suggestions show the name on the left and the code on the right">
</p>

Double-click the top bar to type. Names and codes both work — `平安`, `601933` and `sz000001` all resolve.

Suggestions appear while you type, name on the left and code on the right. **↑ / ↓** to pick, **Enter** to switch, **Esc** to dismiss. The input clears after you submit, ready for the next symbol.

---

## Five periods + moving averages

<p align="center">
  <img src="assets/periods.png" width="880" alt="Left: intraday chart; right: daily chart with MA 5/20/60 (blue / orange / purple)">
</p>

Intraday / 5-day / daily / weekly / monthly. The intraday chart has a **VWAP average price line**; daily and above add **MA 5 / 20 / 60** (blue / orange / purple) with a legend in the top-left corner. The right-click menu also opens the **trend overlay** (trend line + BUY / SELL, see below).

**Scroll to zoom the number of bars**, 20 ~ 300. The period you switch to is remembered for the next launch.

---

## Trend overlay (trend signal)

The headline feature of v2.0: an adaptive filter line drawn on the daily / weekly / monthly chart, with **BUY / SELL** marked where the trend flips. It is a simplified local implementation of the core idea behind the TradingView **Trend SS** script, computed **entirely on your machine with no network requests**.

**Entry**: right-click → **Trend overlay**, three switches. Only `Show trend signal` is on by default; the ribbon is off;
daily / weekly / monthly charts only.

| Switch | Effect |
|---|---|
| Show trend signal (on) | Adaptive filter line (grey dashed) + **BUY / SELL** tags at flips (green / red), auto-avoiding and shifted up near the top |
| Trend ribbon (off) | Gradient area between 14 ALMA envelopes (purple-blue up / green down) behind the candles; hides MA while enabled |
| ALMA averages (on) | Replace MA when the ribbon is on: ALMA Medium (32/0.8/5), plus ALMA Long (128) on weekly / monthly when data allows |

**Per-period defaults**: daily 12 / 2.0 (de-sensitized), weekly 16 / 2.5 (filters small moves), monthly 12 / 1.8 (usable early);
`compute_trend()` reads `TREND_PARAMS` for the current period automatically.

**How it works**: the ALMA-smoothed magnitude of close-to-close moves gives an adaptive threshold; the trend line only moves when
the close deviates beyond it — small swings are filtered out, large ones confirm direction; a down-to-up flip tags BUY, up-to-down
SELL; the last unfinished bar draws no signal, so nothing flickers intraday.

> The trend signal is an indicator demo based on price movement and ALMA smoothing. It is not investment advice.

---

## Crosshair

<p align="center">
  <img src="assets/crosshair.png" width="420" alt="Hovering the chart shows a crosshair and a bubble with the time and price at that moment">
</p>

Hover the chart and the crosshair follows, with a bubble giving the time and price at that moment. Works from the open to the close.

The day's high and low stay at the bottom, so you do not have to compute the range yourself.

**The intraday chart carries one average price line (VWAP)**: volume weighted, `#4A6FA5` in light theme / `#6B9BD2` in dark theme, one step thinner than the main price line and slightly more transparent (an auxiliary role). The current average price is labelled in the top-right corner in the same color as the moving averages.

---

## Watchlist

The bottom of the card shows 3 watchlist rows, and stores up to **20 symbols** internally. Each row shows name + code + **current price** + **live change / points** + **change percentage** (relative to the previous close), red up and green down, just like the main chart.

- **Scroll** to page through the watchlist, or use **↑ / ↓**
- The top-right shows a position marker such as `1-3/10`: which rows are visible out of how many
- Click a row → switch to that symbol
- Right-click → add the current symbol to / remove it from the watchlist
- At 20 symbols you get a notice; new ones are appended (existing ones are not pushed out) and the list scrolls to it
- The right-click menu item **"Edit watchlist.json"** opens the config file in the system editor; after editing, choose **"Reload watchlist"** and no restart is needed (**close the widget before editing**, or reload afterwards, so the file is not locked)
- A symbol found through search that is already in the watchlist → the list scrolls to it and shows "already in watchlist"

---

## Snap to the top edge as a mini ticket

<p align="center">
  <img src="assets/capsule.png" width="880" alt="Drag to the top edge of the screen and release: it shrinks into a mini boarding pass, same width as the expanded card">
</p>

Drag to the **top edge of the screen** and release → it shrinks into a mini boarding pass. It is a crop of the top of the expanded card (the same render), so the font, weight, cell width, digit count and currency label are **exactly identical**; the width is the same too, so only the height changes when it snaps and the visuals do not jump.

Drag along the top edge to slide it; click it to expand back to the full card.

**The left and right edges do not snap** — the window stays where you released it.

---

## System tray

<p align="center">
  <img src="assets/tray.png" width="820" alt="Drag to the bottom edge or click outside the window: it minimizes to the tray, leaving only an icon whose tooltip shows name, price, change and percentage">
</p>

Drag down, or **click anywhere outside the window** → it minimizes to the system tray. Only an icon is left, and hovering shows "name price change percentage".

**How to get the window back**: **left-click** the tray icon → restore (double-click works too); **right-click** → menu (restore / quit). You can also launch the exe again with `--symbol`: the single instance brings the existing window back to the front.

---

## Christmas skin (optional)

Right-click → **Skin** → **Christmas**. Only the color tokens and a few decorations change; **up/down colors, trend signals,
BUY/SELL and the watchlist columns stay the same**:

- **Palette**: pine green + warm gold in the dark theme, cream white + light gold in the light one; flap cells, selected items,
  watchlist rows and the chart average line all follow.
- **Decorations**: a small tree in the top-right, a snowflake next to the symbol, half-circle ticket notches on the card edges,
  a torn line above the watchlist, and a tilted 3D Santa hat drawn over the rounded mask.
- **Status dots**: `LIVE` becomes a little reindeer head, `BREAK` a warm gold lamp, `CLOSED / PRE / AH` stay grey.
- **Snowfall**: its own switch, **off by default**; only the side edges get slow-drifting flakes; it stops when minimized to tray
  or when switching back to the default skin.

Skin and snowfall live in `%LOCALAPPDATA%\Splitflap-quote\settings.json`; "Default" restores everything.

---

## Interaction overview

| State | Action | Behavior |
|---|---|---|
| Expanded | Click anywhere outside the window | Minimize to tray |
| | Drag to the top edge of the screen | Shrink into a mini boarding pass |
| | Drag to the bottom edge of the screen | Minimize to tray |
| Capsule | Click outside | Ignored |
| | Click the capsule | Expand to the full card |
| | Drag along the top edge | Slide |
| Tray | Left-click / double-click the icon | Restore |
| | Right-click | Menu (restore / quit) |
| | Launch the exe again | The single instance brings the existing window back |

**Other actions**: drag the card to move it · double-click the search box to change symbol · click a period to switch · scroll to zoom the number of bars · scroll or **↑↓** to page the watchlist · click a watchlist row to switch · right-click menu (theme / watchlist add-remove / edit watchlist.json / reload watchlist / trend overlay / tray / quit)

**Single instance**: double-clicking the exe repeatedly does not open multiple windows; a second launch brings the existing window back to the front.

---

## Multi-market

| Market | Format | Example |
|---|---|---|
| Shanghai | `sh` + 6 digits | `sh600519` (Kweichow Moutai) |
| Shenzhen | `sz` + 6 digits | `sz000001` (Ping An Bank) |
| Hong Kong | `hk` + 5 digits | `hk01810` (Xiaomi) |
| US | `us` + ticker | `usAAPL.OQ` / `usIXIC` (Nasdaq) |

Stocks, ETFs and indices all work. If you are unsure of the code, search by name (Chinese or English) and the suggestions show the right format.

### Market status and countdown

To the left of the status pill you see the market the current symbol belongs to, its trading session and a countdown, for example `A股 · 早盘 · 03h43m   LIVE`:

- **A-share**: not open / pre-open / morning / lunch break / afternoon / closed / holiday
- **HK**: not open / pre-open / morning / lunch break / afternoon / post-close / closed / holiday
- **US**: pre-market / trading / after-hours / closed / holiday (computed in US Eastern time, with daylight saving time handled automatically)

Status and countdown are recalculated every 15 seconds; crossing a session boundary (lunch break → afternoon, close → next open) redraws and refreshes the quotes automatically. **Symbols in the watchlist that are not LIVE are dimmed**, so the ones that are actually trading stand out.

The footer of the expanded card shows the **volume ratio** after the turnover and turnover-rate values (only for instruments whose endpoint provides it, such as A-shares and ETFs; it is hidden automatically for HK and US).

### Holidays (fetched automatically per year)

Weekends are holidays automatically, and statutory holidays are **maintained automatically — nothing to fill in by hand**:

- **A-share**: yearly fetch of the Chinese public holiday calendar (only working days with `holiday=true`; weekends were closed anyway)
- **HK**: the official Hong Kong public holiday feed, filtered to working days
- **US**: computed locally from the NYSE rules (New Year / MLK / Presidents / Good Friday / Memorial / Juneteenth / Independence / Labor / Thanksgiving / Christmas, including the weekend substitutions; no network access)

The result is cached in `%LOCALAPPDATA%\Splitflap-quote\holidays-cache.json` (current year + next year; no repeated request within 24 hours, fetched on a background thread so startup is not blocked; the previous cache is kept when offline). On a holiday the status reads `休市`, and the countdown skips weekends and holidays (consecutive holidays are skipped too).

Only **full-day closures** are supported; US early closes and ad-hoc exchange announcements are not applied automatically.

---

## Data sources

Everything uses **free public endpoints**, no API key, no registration.

> All endpoints are free public sources, **for personal learning and desktop display only**; do not use them for trading decisions or high-frequency scraping.

| Data | Source |
|---|---|
| A-share / HK / US realtime quotes | Tencent `qt.gtimg.cn` |
| A-share / HK / US intraday and 5-day intraday | Tencent `web.ifzq.gtimg.cn` |
| A-share / HK / US K-line (daily / weekly / monthly) | Tencent `web.ifzq.gtimg.cn` (forward adjusted) |
| **US intraday / 5-day intraday** | Sina `stock.finance.sina.com.cn` |
| Name / code search suggestions | Tencent `smartbox.gtimg.cn` |
| A-share statutory holidays | timor.tech `api/holiday/year/{year}` |
| HK public holidays | Hong Kong government 1823 `www.1823.gov.hk/common/ical/en.json` |
| US holidays | Computed locally from the NYSE rules (no network) |

**Why Sina for US intraday**: Tencent's minute endpoint returns empty data for US symbols, and Sina is the only free source with multi-day intraday data. Sina's 1-minute feed returns stale 2020 data for `.INX` / `.DJI`, so the 5-minute granularity is used throughout.

---

## Run from source

Needs Windows + Python. **Development and testing were done on Python 3.13**; the code uses no 3.10+ specific syntax, so 3.10+ should work in theory, but it was not verified on older versions.

> The official exe is **not code-signed**, so the first launch triggers SmartScreen. Building from source locally avoids this (a locally built file is not flagged as "unknown publisher").

```bash
pip install -r requirements.txt
python splitflap_quote.py

# optional arguments
python splitflap_quote.py --symbol sh600519        # symbol shown on launch
python splitflap_quote.py --watchlist sh000001,sz399001,hk00700
python splitflap_quote.py --debug                  # print rendering diagnostics
python splitflap_quote.py --dump-render out.png    # render one card and exit (self-check)
```

### Packaging

```bash
pip install pyinstaller
powershell -ExecutionPolicy Bypass -File .\build.ps1
# output: dist\Splitflap-quoteV2.0.exe + dist\pet-electron\ (the pet sub-app)
```

> Close the running widget before packaging — if the exe is locked, PyInstaller fails halfway.

The pet sub-app is packaged separately (`cd pet-electron && npm install && npx electron-builder --win dir`, Electron via
`ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/`); the output is ~280 MB (only the `zh-CN` / `en-US` locales are kept
and the runtime files the pet never uses are dropped — see `pet-electron/after-pack.js`).

> **Distribution**: `dist\Splitflap-quoteV2.0.exe` and `dist\pet-electron\` must sit in the same directory (the subdirectory name
> is fixed to `pet-electron`; the main app spawns `SplitflapPet.exe` from there). No network access is needed on first run —
> Electron ships its own Chromium.

### Regenerating the README assets

```bash
python tools/make_readme_assets.py
```

---

## Desktop pet (optional)

A small Clawd sits in the corner of the desktop and changes state with the market. **Off by default**; with it off the app behaves exactly as before.

![Pet next to the main card](docs/pet/scenes/card-pet-idle.jpg)

*The pet sits right next to the main card (captured on the real desktop wallpaper)*

### State machine

Market events → state → animation. Priority `error > approval > success > working > editing > thinking > idle > sleeping`,
each with a minimum display time (error 5s / approval 4s / success 3s / working·editing·thinking 1s / idle·sleeping 0.5s).

| State | Trigger | |
|---|---|---|
| **idle** | calm quotes | <img src="docs/pet/states/idle.gif" width="520" alt="idle"> |
| **thinking** | fetching quotes | <img src="docs/pet/states/thinking.gif" width="520" alt="thinking"> |
| **working** | symbol switched twice within 10s | <img src="docs/pet/states/working.gif" width="520" alt="working"> |
| **editing** | market open / manual edit | <img src="docs/pet/states/editing.gif" width="520" alt="editing"> |
| **approval** | down > 2% / signal flip | <img src="docs/pet/states/approval.gif" width="520" alt="approval"> |
| **success** | up > 3% | <img src="docs/pet/states/success.gif" width="520" alt="success"> |
| **error** | down > 5% / quote failed | <img src="docs/pet/states/error.gif" width="520" alt="error"> |
| **sleeping** | idle sleep / market close / DND | <img src="docs/pet/states/sleeping.gif" width="520" alt="sleeping"> |

### Interaction

| | |
|---|---|
| <img src="docs/pet/states/bubble.gif" width="420" alt="气泡"><br>**Bubble**: click to show, 📌 to pin, alerts pop for 6s | <img src="docs/pet/states/drag.gif" width="420" alt="拖拽"><br>**Drag**: squinting face, anchored to the cursor, clamped on release |
| <img src="docs/pet/states/dizzy.gif" width="420" alt="眩晕"><br>**Dizzy**: 5 turns in 3s → 5.5s of stars | <img src="docs/pet/eye-follow.gif" width="420" alt="眼睛跟随"><br>**Eye tracking**: pupils follow the cursor, body and shadow shift with it |

**HTTP hook**: `POST /state` drives the same state machine and bubble:

<img src="docs/pet/states/hook.gif" width="480" alt="HTTP hook">

### Mini (edge snapping)

| | |
|---|---|
| <img src="docs/pet/states/mini-snap.gif" width="420" alt="mini snap"> | <img src="docs/pet/states/mini-wave.gif" width="420" alt="mini peek"> |

Crabwalk to the nearest edge → parabola jump → mini-enter → parked; hovering peeks out with a wave (**the waving hand always
faces the screen center**), retracting when the cursor leaves. Mirrored on the left, eyes inward at rest, along the movement while sliding.

### Also

- **DND / meeting**: DND sleeps immediately and blocks events; meeting mode hides for 30 min / 1 / 2 h and restores on demand.
- **Position memory**: `pet.pet_pos`, restored on start and clamped into the primary workArea.
- **Toggle**: main card right-click → 桌宠 cascade (module / show / mini / sleep / meeting / bubble / auto alerts).

![Pet menu](docs/pet/context-menu.png)

*Main card right-click → 桌宠 cascade (on the real desktop wallpaper)*

### Implementation & extensions

The pet is a standalone Electron sub-app (`pet-electron/`): the Python main app only emits events and pushes menu settings;
the state machine, dual window, dragging, mini mode, eyes, bubble, sleep, DND, dizzy, position memory, meeting and the HTTP hook
all live in Electron (DIP throughout, no cross-process coordinate reconciliation).

- **Theme is data-driven**: state→asset map, mini slots, eye parameters, hit boxes, bubble colours, priority, minimum display times
  and the accessory layer live in `pet-electron/theme/theme.json`, with assets under `pet-electron/assets/<theme>/`.
  **Swapping a theme = swapping the folder + config, no code changes**; external themes via `pet.theme_dir` (restart to apply);
  the `accessories` layer is reserved (empty in v1).
- **Local HTTP hook**: with `pet.hook_port` > 0, `POST 127.0.0.1:<port>/state` with one event JSON drives the pet (same state
  machine, subject to priority / durations / DND / meeting; **no authentication**, loopback only). Off by default.

Field-by-field details: [docs/guides/features.md](docs/guides/features.md).

---

## Known limitations

- **Windows only.** It uses Win32 APIs (borderless window, color-key transparency), tkinter and Windows system font paths.
- **The exe is unsigned** → SmartScreen intercepts the first launch; choose "Run anyway".
- **US 5-day intraday is coarse**: only 5-minute bars (78 points per day), because that is the only granularity Sina provides.
- **No real pre-market or after-hours intraday data for US**, only the regular session.
- **Font paths are hard-coded** in the source (Microsoft YaHei, Segoe UI, Consolas). On another system or a stripped-down Windows install the fonts may be missing and it falls back to the default font.
- **The watchlist** lives at `%LOCALAPPDATA%\Splitflap-quote\watchlist.json` (a fixed user directory, so it survives updates, moving the exe and cleaning the Downloads folder; older locations next to the exe or under `StockQuoteWidget` migrate automatically), up to 20 symbols; edit the file and use the right-click menu item "Reload watchlist".
- **The trend signal** is an indicator demo based on price movement and ALMA smoothing, not investment advice.
- **Multi-market status** uses weekdays plus an automatically fetched holiday table (A-share / HK fetched per year and cached, US computed locally from the NYSE rules, with US daylight saving time handled); full-day closures are supported, **early closes, ad-hoc closures and exchange announcements are not**.
- **Desktop pet (optional module)**: primary screen only (edge detection / clamping / snapping / position memory use the primary workArea); theme changes / external themes take effect after a pet restart; bubble width / lines are CSS-controlled (`bubble.width` / `maxLines` in `theme.json` not wired yet); the local HTTP hook has no authentication; the packaged build is smoke-tested only (windows appear, 0 leftover processes, settings restored) while the dev e2e covers 42 state-machine and interaction checks.

---

## Star History

<p align="center">
  <a href="https://www.star-history.com/#Tuus-Ai/Splitflap-quote&Date">
    <img src="https://api.star-history.com/svg?repos=Tuus-Ai/Splitflap-quote&type=Date" width="880" alt="Star History Chart">
  </a>
</p>

---

## Development notes

Single file `splitflap_quote.py`, about 3700 lines, no framework; plus an optional `pet/` package (desktop pet, disabled by default).

**Rendering**: the whole card is drawn with Pillow into one RGBA image and then pasted onto a tkinter Canvas (tkinter cannot draw rounded corners, flap cells or gradients). It is drawn at 2x supersampling and then shrunk to physical pixels with the BOX filter — not LANCZOS, because shrinking 2x with LANCZOS produces ringing on high-contrast edges.

**Rounded transparency**: Tk's PhotoImage does not support per-pixel alpha (testing on 8.6 showed the alpha channel is dropped), so the `-transparentcolor` color key is used instead. The color key only removes pixels that are **exactly** the key color, so edges must contain only "card color" and "pure key color" — intermediate values are not removed cleanly.

**DPI**: canvas coordinates are physical pixels and the PhotoImage must match the physical size, so the render uses the screen scale factor (`winfo_fpixels("1i")/96`).

**Minimize on outside click** uses the **low (latched) bit** of `GetAsyncKeyState` for press detection plus a check that the cursor is outside the window rectangle, polled every 60ms. Looking only at the high bit misses clicks shorter than the polling interval.

---

## Acknowledgements

- Clawd pixel art references [clawd-tank](https://github.com/marciogranzotto/clawd-tank) by [@marciogranzotto](https://github.com/marciogranzotto)
- The desktop wallpaper behind the README pet GIFs is the author's own classical-painting asset (`docs/pet/bg-cranes.jpg`)
- The Clawd character design belongs to [Anthropic](https://www.anthropic.com). This is an unofficial fan project, not affiliated with Anthropic; the pet assets are not covered by the MIT licence — see `pet-electron/assets/clawd/ASSETS-NOTICE.md`
- Market data comes from public Sina / Tencent endpoints, for display only

---

## License

[MIT](LICENSE) © 2026 Tuus-Ai

The desktop-pet module's **code** (`pet/`, `pet-electron/`, `tools/`, and the pet hooks in the main program) is MIT as well: state machine, windows, interaction and rendering are an independent implementation; state machine and animation rules are our own, based on publicly observable behavior and general design.

The bundled **Clawd SVG assets and the animation styles embedded in them**: the character is © Anthropic / its original authors. They are **not covered by MIT**, and this is an unofficial fan project with no affiliation or endorsement from Anthropic. The repository ships Clawd only — no other characters — and `tools/strip_svg.py` writes its style-stripped variants to `pet-electron/assets/clawd-static/` so it never overwrites the runtime assets. See `pet-electron/assets/clawd/ASSETS-NOTICE.md`.

---

<p align="center">
  Author: <a href="https://github.com/Tuus-Ai">Tuus-Ai</a> · More projects: <a href="https://github.com/Tuus-Ai">github.com/Tuus-Ai</a>
</p>
