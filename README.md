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

> **v2.0 update**
>
> **New: Christmas skin** (right-click → Skin → Christmas / Default) — pine green + warm gold + cream palette, **up/down colors unchanged**; a small Christmas tree in the top-right corner, a bare-eye 3D Santa hat on the top-left, a **reindeer head** with antlers as the `LIVE` dot, a warm gold lamp dot for `BREAK`, a stub-style selected state, gold lines and gradients on the flap cells, warm gold accents in the chart; the mini capsule and the tray icon follow; snowfall is **off by default**. See [Christmas skin (optional)](#christmas-skin-optional).
>
> **Trend overlay, final form** (right-click → Trend overlay, three switches) — `Show trend signal` (filter line + BUY / SELL, with per-period defaults: daily 12/2.0, weekly 16/2.5, monthly 12/1.8, and label anti-collision); `Trend ribbon` (off by default; when enabled it **hides MA 5/20/60 and uses ALMA32 instead**, adding ALMA128 on weekly / monthly charts when there is enough data, with the legend switching accordingly). See [Trend overlay (trend signal)](#trend-overlay-trend-signal).
>
> **Carried over since v1.27**: every watchlist row shows **live price / change / change %** (15s refresh); the change amount appears under the percentage on the main card, in the mini capsule and in the tray tooltip; the intraday chart has a **VWAP average price line**; the watchlist is stored at `%LOCALAPPDATA%\Splitflap-quote\watchlist.json` (survives shutdown and updates, older locations migrate automatically); the white flash on first double-click is fixed; all price displays use one decimal rule per instrument (ETF 3 digits, indices 2, A-share 2, HK 3).

---

## Quick start

[**Download the latest release**](https://github.com/Tuus-Ai/Splitflap-quote/releases/latest) → grab `Splitflap-quoteV2.0.exe` (about 31 MB) and double-click it. No Python needed.

Requirements: **Windows 10 / 11** (64-bit).

> **The first launch shows a SmartScreen "unknown publisher" warning** — the exe is not code-signed (personal project), choose **More info → Run anyway**.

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

**Entry**: right-click → **Trend overlay**, three switches. By default only `Show trend signal` is on; the trend ribbon is off (ALMA is checked but only applies when the ribbon is on). It only applies to daily / weekly / monthly charts (intraday and 5-day are excluded to avoid flicker).

- **Show trend signal** (on by default) — an adaptive filter line (**low-saturation cyan / grey dashed**, distinct from the solid MA lines) plus small **BUY / SELL** tags at flips (BUY green below the bar, SELL red above it). Tags keep 6~8px of spacing based on the trend amplitude, and a SELL near the top moves above the previous bar.
- **Trend ribbon** (off by default) — 14 ALMA lengths (8 ~ 56) sampled into an upper and lower envelope, rendered like the intraday chart's "top line + downward gradient area": **purple-blue** while rising, **green** while falling, drawn behind the candles. When enabled it **hides MA 5/20/60 and replaces them with ALMA lines** (see below), so the chart never shows two sets of averages at once.
- **ALMA moving averages (replace MA when the ribbon is on)** (checked by default) — with the ribbon on: MA5/20/60 are hidden and **ALMA Medium (32/0.8/5)** is drawn instead (warm gold); with enough weekly or monthly data **ALMA Long (128)** is added (ice blue grey, skipped when there is not enough data so no half line is drawn); the top-left legend switches from `MA5 MA20 MA60` to `ALMA32` / `ALMA128`. Turning the ribbon off restores MA and hides ALMA; unchecking it means no ALMA is drawn in ribbon mode.

**Per-period defaults**: the same trend signal uses different trigger parameters per timeframe (smoothing length / amplitude multiplier), calibrated for each period — daily is de-sensitized, weekly filters small moves, monthly keeps early bars usable on a 3–5 year chart. `compute_trend()` reads `TREND_PARAMS` for the current period automatically, so there is nothing to configure:

| Period | Smoothing length | Amplitude multiplier | Notes |
|---|---:|---:|---|
| Daily | 12 | 2.0 | The de-sensitized daily preset, noticeably fewer flips |
| Weekly | 16 | 2.5 | Blunter than daily, filters weekly-scale noise |
| Monthly | 12 | 1.8 | Window shortened to 12 so a 3–5 year monthly chart produces signals after the first 11 bars; about 18 signals per 240 monthly bars (roughly every 13 months) |

If two BUY / SELL tags are too close horizontally, the later one is skipped instead of turning into a strip of stickers. Tags also avoid the **MA / ALMA legend area** in the top-left: on overlap they move down below the legend (not onto the same row, which would look like an extra legend entry). Both themes use the same "tinted background + tinted text" scheme for BUY / SELL: **light background with dark text** in the light theme, **dark background with bright text** in the dark theme, so contrast stays consistent.

**How it works, briefly**:

1. Smooth the absolute close-to-close movement with ALMA to get an "adaptive amplitude";
2. the filter line only follows the close when it moves more than that amplitude, and holds otherwise — small moves are filtered out, large moves confirm a direction;
3. the filtered line moving up means an uptrend, moving down means a downtrend; a flip from down to up marks **BUY**, up to down marks **SELL**;
4. signals are confirmed on the close: the last, still-forming bar does not print a signal, which avoids intraday flicker; nothing is shown when there is not enough data.

Switches redraw immediately; the computation only reruns when the data changes (cached, so the UI never stutters).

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

Right-click → **Skin** → **Christmas** (the other option is "Default"). Only the color tokens and a few decorations change; **up/down colors, trend signals, BUY / SELL and the three watchlist columns stay the same**:

- **Ticket stub structure**: the long lines across the top and left edges are gone, replaced by a 24px **short L-shaped corner mark** (warm gold / pine green at low opacity); in expanded mode a semicircular **stub notch** sits at the middle of each side edge (r=5px, cut out with the transparency color key, clear of the flap cells and the watchlist); above the watchlist a **faint dashed line with small holes** acts as a tear line.
- **Top markers**: a small **Christmas tree line drawing** in the top-right corner; a small snowflake next to the name and code; faint snow in the four corners plus very faint dots along the edges.
- **Dark theme**: deep pine-green-grey card background; flap cells in **deep pine green with a very faint pine gradient and warm gold top/bottom lines** (digit colors unchanged); a thin warm gold card border; the selected period uses a **pine green background with warm gold text**; the selected watchlist row gets a pine green background and a pine green stub line on the left.
- **Light theme**: **cream white** card background; flap cells in **warm off-white with a light gold stroke and a cream gradient**; selected items in pine green with cream text; the selected watchlist row uses a light pine background with a warm gold stub line; watchlist red/green numbers are about 7% darker and BUY / SELL tag text is darker too.
- **Status dot**: in the Christmas skin the `LIVE` dot becomes a **reindeer head with antlers** (warm gold / pine green); `BREAK` becomes a warm gold lamp dot; `CLOSED / PRE / AH` stay grey.
- **Chart**: the intraday down-area leans pine green, the average price line becomes **light warm gold**, and the zero axis and crosshair pick up some warm gold; trend, MA and BUY / SELL semantics are unchanged.
- **Capsule / tray**: the mini capsule stays compact (no notch, no left line) and only carries the top line, gold flap lines, the tree and the status dot; the tray icon gets the same small tree on the top-right of the avatar.
- **Bare-eye 3D Santa hat** in the top-left of both the expanded card and the mini capsule (red hat body, white fur trim, white pom-pom), drawn after the rounded mask so it crosses the corner (scaled down in the capsule so it does not cover the name).
- **Snowfall**: a separate switch in the submenu, **off by default**; when enabled, 16 flakes land only in the left and right edge bands (never in the price or the middle of the chart), 4 slightly brighter plus 12 very faint, drifting extremely slowly; it stops when minimized to the tray or when switching back to the default skin.
- The skin and snowfall state are stored in `%LOCALAPPDATA%\Splitflap-quote\settings.json`; switching back to "Default" restores everything in one click.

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

The pet sub-app (`cd pet-electron && npx electron-builder --win dir`) is ~280 MB: only the `zh-CN` / `en-US` locales are
kept (the other 53 .pak files are 49 MB), and `after-pack` drops the runtime files the pet never uses (`ffmpeg.dll` media
decoding, `dxcompiler.dll` D3D12 shader compiler, `electron_wer.dll` crash reporting, the two Chrome browser-UI .pak files)
— about 28 MB in total. `vulkan-1.dll` / `vk_swiftshader.dll` (software rendering fallback) and `d3dcompiler_47.dll`
(ANGLE D3D11) are kept.
>
> The main exe contains only the Python code; the pet renderer is a **standalone Electron sub-app** (`pet-electron/`, an
> electron-builder artifact) that `build.ps1` copies to `dist\pet-electron\`. To package the pet sub-app:
>
> ```bash
> cd pet-electron
> npm install                                   # if needed (electron download uses the npmmirror mirror, see below)
> npx electron-builder --win dir                 # output: pet-electron/dist/win-unpacked/
> ```
>
> **Distribution**: `dist\Splitflap-quoteV2.0.exe` and `dist\pet-electron\` must sit **next to each other** (the folder
> must be named exactly `pet-electron` — the main app spawns `SplitflapPet.exe` from there). The Electron runtime is
> ~300MB (the whole `win-unpacked` folder), the main exe is a dozen MB. No network or extra runtime is needed at first
> launch (Electron bundles Chromium; the main app itself only needs the OS).

### Regenerating the README assets

```bash
python tools/make_readme_assets.py
```

---

## Desktop pet (optional)

A small Clawd sits in the corner of the desktop and changes state with the market. **Off by default**; with it off the app behaves exactly as before.

![State changes](docs/pet/states.gif)
*Market events drive the state: thinking → working → editing → approval → success → error → sleeping (by priority and minimum display time)*

### At a glance

| Feature | What it does |
|---|---|
| State machine | 8 states + priority + minimum display time, driven by market events (see "State machine" below) |
| Interaction | click / triple-click annoyed / double-click / drag / spin-to-dizzy / hover peek |
| Mini mode | crabwalk to the edge, mirrored on the left (the waving hand always faces the screen center), look inward at rest, look along the movement while sliding |
| Sleep / DND / meeting | idle sleep sequence, DND sleeps immediately and blocks events, meeting hides for 30 min / 1 / 2 h |
| Bubble | brief / detailed / off, 📌 pin, important alerts auto-pop for 6s |
| Position memory | `pet.pet_pos`, restored on start and clamped into the primary workArea |
| Local HTTP hook | `pet.hook_port` + `POST /state` (optional, off by default) |
| Themes / accessories | `theme.json` + `assets/<theme>/`, swap without code changes, accessory layer reserved |

### Demos

| | |
|---|---|
| ![Eye tracking](docs/pet/eye-follow.gif)<br>*Eyes follow the mouse + blink; idle random animation after the cursor rests* | ![Bubble](docs/pet/idle-bubble.gif)<br>*Bubble: click to show → 📌 pin (stays) → unpin → auto-hide* |
| ![Dragging](docs/pet/drag.gif)<br>*Dragging: squinting `> <` + dangling leg, back to idle on release* | ![Dizzy](docs/pet/dizzy.gif)<br>*Dizzy: 5 turns in 3s → 5.5s spiral eyes + stars* |
| ![Mini snap](docs/pet/mini-snap.gif)<br>*Mini mode: crabwalk → parabola jump → mini-enter → parked* | ![Mini peek](docs/pet/mini-wave.gif)<br>*Peek: hover to wave and blink, retract on leave; no wave/peek while asleep* |
| ![Sleep and DND](docs/pet/sleep-dnd.gif)<br>*idle → yawn → doze → collapse → sleep → wake on click; DND sleeps immediately / wakes on DND off* | ![Pet menu](docs/pet/context-menu.png)<br>*Main card right-click → 桌宠 cascade* |

### Architecture

**Pure Electron pet**: the pet itself (state machine / window / interaction / coordinates) lives entirely in the standalone Electron sub-app `pet-electron/`.

- **The Python main app** only does two things: **emit market events** (quote refresh / threshold / signal / market state → `emit`) and
  **push menu settings** (local IPC on `127.0.0.1`, newline-delimited JSON: `{t:'ev',...}` events / `{t:'cfg',...}` settings).
- **Electron owns everything else**: state machine (priority / durations / sleep / DND), dual window, dragging, mini phase machine,
  eye tracking, bubble, dizzy, position memory, meeting hide / restore, local HTTP hook. Windows, coordinates, DPI and screen
  detection are all Electron-native (screen API, DIP everywhere) — no cross-process state / coordinate / hit reconciliation.
- **Window**: `transparent + frame:false + alwaysOnTop + skipTaskbar + focusable:false` — a true per-pixel transparent layered window
  (no white box, no black frame, no taskbar / ALT-TAB entry, never steals focus).
- **Dual window**: the render window is permanently `setIgnoreMouseEvents(true)`; the input window hitWin = **body bounding box**
  (transparent + setShape, expanded by the current state / bubble) receives pointer events. **All clamping / snapping / expand target /
  position memory act on hitWin**; the render window only syncs (= hitWin position + fixed render offset). Hit testing uses only the
  character body (body / limbs / eyes, from the theme `hitBoxes`): the working computer / code window, question marks, stars, dizzy
  stars, the peek overflow and the bubble are **not clickable, never show the hand cursor, never start a drag**; only the wide hit box
  (error / notification) widens it. The render region is the whole window, so overflowing animation is not clipped.
- **Dragging**: on press the anchor (cursor offset relative to hitWin) is recorded; each frame hitWin = cursor − anchor (absolute lock,
  1.5 DIP dead zone); no clamping during the drag — on release it is clamped to the primary workArea symmetrically on all four sides.
  Blank-corner clicks fall through to desktop icons / windows behind; hover `cursor:grab`, press `grabbing`; a physical-button watchdog
  (GetAsyncKeyState, armed only for real button presses) covers a lost pointerup.
- **Single-screen lock**: edge detection / clamping / snapping / position memory all use the primary workArea; snap line = body at the
  edge ±30 DIP.
- **Dev mode**: needs Electron under `pet-electron/node_modules` (`cd pet-electron && npm install`, downloads via
  `ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/`); without Electron the pet doesn't show and the main app keeps running.
- **Process lifecycle**: normally 1 main app (bootstrap + main under onefile) + 1 SplitflapPet.exe (plus its renderer / GPU / network
  children). If Electron crashes the main app restarts it (gives up after 3 in a row); when the main app exits or crashes Electron
  follows via socket EOF + parent-PID polling; orphans are cleaned up on startup without killing healthy children; on exit it waits 2s
  then force-kills. Spawned with `CREATE_NO_WINDOW`.

### State machine

Rules in `pet-electron/state.js`; timings in `pet/config.py`, overridable via `pet` in `settings.json`.

- **Priority** (high → low): `error > approval > success > working > editing > thinking > idle > sleeping`
- **Minimum display time** (prevents flicker): error 5s, approval 4s, success 3s, working / editing / thinking 1s, idle / sleeping 0.5s —
  a lower-priority event may only preempt after this has elapsed.

| Market event | Pet state |
|---|---|
| `quote.refresh.start` (fetching quotes) | thinking |
| `quote.refresh.ok` (calm quotes) | idle (+ bubble text) |
| Two refreshes within 10s (switching symbols) | working |
| Down more than 2% / signal flip (`quote.threshold` warn / `signal.flip`) | approval |
| Down more than 5% / quote fetch failed (`quote.threshold` error / `quote.error`) | error |
| Up more than 3% (`quote.threshold` success) | success |
| `market.state` LIVE / `user.edit` | editing |
| `market.state` CLOSED; or the idle sequence | sleeping |

```
State diagram (simplified):
  event(error) ───────────────→ error 5s ──(transient expires)──→ base
  event(approval/success) ───→ approval 4s / success 3s ──→ base
  event(thinking) ──→ thinking ─→ working(≥2 within 10s) ─→ editing
  idle ──(60s)──→ yawn 3s ──→ drowsy 20s ──→ collapse 1.5s ──→ sleeping
  sleeping ──(click/drag/event → wake 1.5s)──→ idle
  dnd on ──→ sleeping (skips dozing; blocks events); dnd off ──→ wake 1.5s ──→ idle
```

- **Sleep sequence (idle → yawn → doze → collapse → sleep)**: idle 60s → yawn 3s → drowsy 20s → collapse 1.5s → sleeping; waking
  (click / press-to-drag / a non-DND event) plays wake 1.5s.
- **Asleep ignores mouse activity**: while sleeping (and during yawn / drowsy / collapse) mouse movement and hover **never wake or
  interrupt it**, and the eyes stop following; **only a click / press (drag start) or a non-DND event** wakes it — dragging and eye
  tracking resume after that.
- **Market close = sleeping**: `market.state` CLOSED goes straight to sleeping (no yawn sequence), so when parked in mini after the
  close it shows mini-sleep — **no wave, no hover peek**; a click wakes it.
- **DND (do not disturb)**: skips yawn / dozing, goes straight to sleeping (mini uses mini-enter-sleep and rests at mini-sleep) and
  **blocks events**; turning DND off plays wake 1.5s.
- **Idle animations**: the base idle frame sits for 10s, then a random idle animation plays (look 6.5s / bubble 13.5s / reading 14s) and
  it returns to the base frame — only the picture changes; alerts interrupt at any time. The bubble frame is mirrored when the pet sits
  on the right half of the screen.
- **While the mouse moves**: the eyes keep tracking and **no automatic expression changes happen** (random idle / eggs / dozing don't
  start; a playing random idle is interrupted back to follow); they resume 1.2s after the mouse stops (except while asleep / dozing).
  Dizzy, clicks / double-click, bubble and mini unlock take priority over tracking.

### Interaction and bubble

- **Click** plays click-left / click-right and toggles the bubble; three clicks within 1.5s make it annoyed; **double-click** plays
  `double` (question mark).
- **Drag** switches to react-drag (squinting `> <` + dangling leg); the cursor stopping for 1.2s falls back to the idle frame and
  snaps back the moment it moves again.
- **Dizzy**: five full turns of the mouse within 3 seconds (slow turns, restarting after a pause, back-and-forth wiggling do not count)
  make it dizzy for 5.5s (logical state unchanged, 7s cooldown).
- **Eyes** follow the mouse (max offset 3, body / ground shadow at 0.33 / 0.3); blinking and breathing come from the SVG's own
  animation. While asleep a click wakes it (wake animation) and shows the "已收盘，睡觉" bubble.
- **Bubble**: hidden by default — state changes only update the text. Click the pet to show it; click again, click outside the bubble
  and the pet, or 4s without interaction to hide. The 📌 at the right pins it (no auto-hide, content still updates), click again to
  unpin. Important alerts (approval / error / threshold / trend signal) pop once for 6s; turn off in the right-click menu (or via DND /
  meeting). **Fixed width** (brief 248px one line, detailed 320px two lines), long text truncated with …; shown below the pet, white
  background dark text, 6px corners + faint outline + small tail, clearance on the right for the pin.

### Toggle and position memory

- **Toggle**: everything lives in the **main card right-click 桌宠 cascade** (**the pet itself opens no right-click menu**): module,
  show, **mini mode → sleep (DND) → meeting mode** (hide 30 min / 1 h / 2 h, hides and silences, shows time left, restores automatically;
  ending early brings it back **and clickable and draggable again**), bubble (brief / detailed / off), auto alerts. Check states go to the
  `pet` key of `%LOCALAPPDATA%\Splitflap-quote\settings.json`. Once minimized to the tray, the tray menu also has "桌宠：显示/隐藏".
- **Position memory**: the window position (normal / mini) is written to `pet.pet_pos` (logical px) on drag release, slide end and exit,
  restored on startup and clamped into the primary workArea.

### Mini / edge snapping

Two ways into mini (menu toggle and drag-to-edge stay **consistent**, both persist to settings):

1. **Turning on 极简模式**: switches to the crabwalk sprite, walks slowly (0.12px/ms, ease-out quad) toward the nearest edge → **350ms
   parabola jump fully off-screen** from the 25%-out point (40px arc peak) → 300ms pause → lands at the mini spot → **mini-enter 3.2s**
   → mini-idle.
2. **Drag-to-edge**: dragging in normal mode may push the window 25% off-screen; releasing within ±30px of the 25%-out line (**never
   while the button is held**, dragging back inside never snaps) → **100ms slide** to the mini spot + mini-enter 3.2s.
3. **Clicking the snapped pet**: **350ms parabola jump** (40px arc) back to its pre-mini position (clamped on-screen, pushed 100px clear
   of the snap zone). The snapped state **only responds to left-click**: no drag, no right-click.

- **Snapped side**: on the right the artwork is used as-is (the waving hand is the left one, pointing inward); **on the left everything
  is mirrored** (the waving hand becomes the right one, pointing inward, body and animation direction flipped).
- **Eye direction**: at rest **inward** (right when snapped left, left when snapped right); **while sliding, along the movement
  direction** (left while sliding left, right while sliding right); peeking or expanding restores full mouse tracking; asleep / DND
  keeps mini-sleep. The eyes turn inward as soon as the pet lands (during the enter animation), not only after it ends.
- **Mini state slots**: mini-idle (default; SVG carries breathing / blinking / arm swing), mini-enter / mini-enter-sleep (entry; DND
  uses enter-sleep), mini-working, mini-alert / mini-happy / mini-sleep, mini-peek (hover peek). Cropped at the same size
  (`offsetRatio 0.486`, no scaling, no bubble).
- **Peek**: moving the mouse to the snapped spot makes it peek out with a wave + blink, retracting without a click; **the waving hand
  always faces the screen center** (as-is on the right with the left hand, mirrored on the left with the right hand); **while asleep
  (market closed / DND) it stays at mini-sleep with no wave and no hover peek**.

### Events and local HTTP hook

Quote refreshes, threshold crossings, trend-signal flips and market-state changes emit internal events that the pet subscribes to:

```json
{ "type": "quote.threshold", "message": "⚠️ 贵州茅台 -5.50%", "symbol": "sh600519", "ts": 1766620800.0,
  "level": "error", "data": { "icon": "🚨", "name": "贵州茅台", "price": "1410.00", "pct": "-5.50%" } }
```

`type`: `quote.refresh.start` / `quote.refresh.ok` / `quote.error` / `quote.threshold` / `signal.flip` / `market.state` / `user.edit`.
`level` (optional): `info` / `warn` / `error` / `success`; `data` (optional): fields used by the bubble templates. Thresholds and
signals are de-bounced: one event per level, re-armed only after the value falls back and crosses again.

**Local HTTP event endpoint (optional, off by default)**: set `pet.hook_port` > 0 in `settings.json` and Electron starts a minimal HTTP
endpoint on `127.0.0.1:<hook_port>`; `POST /state` one JSON event like the above to drive the pet (64KB body limit, 400 on bad JSON).
No UI and **no authentication** — binding to `127.0.0.1` is the only protection; leave it unset (0) to keep it off.

Hook events take the **same state-machine path** as the internal market events: they switch the state animation (thinking /
working / editing / approval / success / error / sleeping), update the bubble and auto-pop it by the same rules (approval /
error / success / threshold / signal), honour priority and minimum display time, are blocked during DND and meeting mode, and
wake the pet from sleep on a non-DND event. Without `data` fields the bubble falls back to the `message` text.

![HTTP hook](docs/pet/hook-states.gif)
*`curl POST /state` driving the pet: threshold warn → approval + bubble, threshold error → error + bubble, market.state CLOSED → sleeping + bubble*

```bash
curl -X POST 127.0.0.1:23333/state -d '{"type":"quote.threshold","message":"⚠️ 茅台跌破 1500","symbol":"sh600519","level":"warn"}'
```

### Themes and extensions (swapping themes / accessories)

The theme is **data-driven** — the state→asset map, mini slots, eye coordinates / mirroring, hit boxes, bubble colours, priority,
minimum display times and the accessory layer all live in `pet-electron/theme/theme.json`, with assets under
`pet-electron/assets/<theme>/` (`*.svg` + `mini/*.svg` + `accessories/`). **Swapping a theme = swapping the asset folder + theme.json,
no code changes**:

- **Built-in theme**: `pet-electron/theme/theme.json` + `pet-electron/assets/clawd/` (packaged: `resources/theme/` and `resources/assets/clawd/`).
- **External theme**: create a folder with `theme.json` and `assets/<name>/`, set `pet.theme_dir` in
  `%LOCALAPPDATA%\Splitflap-quote\settings.json` to that folder, restart the pet (takes effect on next start; `pet.theme_id` stores the id).
- **State → animation table** (a theme only replaces assets and mappings; state-machine logic is untouched):
  - `states.<state>.file` (idle / thinking / working / editing / approval / error / success / sleeping / drowsy / dizzy / drag / yawn /
    collapse / wake) + `minDisplaySec`
  - `priority` (error 7 > approval 6 > success 5 > working 4 > editing 3 > thinking 2 > idle 1 > sleeping 0)
  - `mini.states` (idle / enter / enter_sleep / crabwalk / peek / working / alert / happy / sleeping) + `mini.offsetRatio`
  - `idleAnimations` (`file` / `sec` / `mirrorOnRight`); `reactions` (`click_left` / `click_right` / `annoyed` / `double`: `files` + `sec`);
    `workingTiers` (`min` + `file`)
  - `eye` (`ratioX` / `ratioY` / `maxOffset` / `bodyScale` / `shadowShift` / `followStates`)
  - `hitBoxes` (`default` / `sleeping` / `wide` / `perFile` / `wideFiles` / `sleepingFiles`, SVG user units)
  - `bubble` (`bg` / `fg` / `stroke` / `radius` / `padding` / `fontSize` / `lineHeight` / `width` / `maxLines` / `pin`)
- **Accessory layer (reserved extension point, empty in v1)**: the `accessories` array in `theme.json`; the renderer already has an
  `#accessories` mount point. Each item: `{ "id": "cowboy-hat", "file": "accessories/hat.svg", "slot": "head", "x": 0, "y": 0,
  "scale": 1, "z": 5, "when": { "always": true } | { "states": ["idle","success"] } | { "random": { "chance": 0.1 } } }`.
  `file` points at an SVG under `assets/<theme>/accessories/`; `slot` is `body` or `head` (head scales from its bottom edge).
- The bundled Clawd assets are the unmodified SVGs: breathing, blinking, arm movement and the per-state vignettes come from the
  `<style>` embedded in each SVG; the pet only swaps frames, translates `#eyes-js` / `#body-js` / `#shadow-js` and measures the hit
  rectangle. See `pet-electron/assets/clawd/ASSETS-NOTICE.md`.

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
- **Desktop pet (optional module)**: primary screen only (edge detection / clamping / snapping / position memory use the primary workArea); theme changes / external themes take effect after a pet restart; bubble width / lines are CSS-controlled (`bubble.width` / `maxLines` in `theme.json` not wired yet); the local HTTP hook has no authentication; the packaged build is smoke-tested only (windows appear, 0 leftover processes, settings restored) while the dev e2e covers 32 state-machine and interaction checks.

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
