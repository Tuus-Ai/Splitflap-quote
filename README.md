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
# output: dist\Splitflap-quoteV2.0.exe
```

> Close the running widget before packaging — if the exe is locked, PyInstaller fails halfway.

> Do not drop `--add-data pet\assets` / `--add-data pet\web` or `--collect-all pywebview` / `clr_loader` / `pythonnet` from `build.ps1`:
> without them the bundled pet process cannot read its assets or page and never starts (the main app is unaffected, you just get no pet).
> In the packaged exe the assets are read from `sys._MEIPASS` (`pet/window.py:_res`).

### Regenerating the README assets

```bash
python tools/make_readme_assets.py
```

---

## Desktop pet (optional)

A small Clawd sits in the corner of the desktop and changes state with the market. **Off by default**; with it off the app behaves exactly as before.

**Architecture (separate process)**: the pet is its **own process**, spawned by the main app with `--pet-worker --pet-port N --pet-parent-pid N`. It runs pywebview + WebView2 to render SVG/CSS animation and the state machine; the main app **never imports pywebview** and only talks to it over local IPC (`127.0.0.1`, newline-delimited JSON) to send events and receive geometry / right-click menu requests. Requires `pywebview` + `pythonnet` (both in `requirements.txt`, only used when the pet is enabled). Hit testing, cursor and dragging all use the **character body box** mapped from the original's `hitBoxes` (body / limbs / eyes): the working state's computer/code window, question marks, stars, the mini peek overflow and the bubble are **not clickable, never show the hand cursor, and never start a drag**; only `wideHitboxFiles` (error / notification) widen the box. The window Region is shrunk to **body + top overflow margin + bubble** (not the whole SVG element box), so the blank corners of the element box **are not part of the window and clicks truly fall through** to the window behind (desktop icons become clickable); on top of that, `WM_NCHITTEST` answers `HTTRANSPARENT` for the overflow outside the body/bubble. Hovering keeps the arrow over blank space and shows the hand only on the body; during a drag the whole window responds, and on release it shrinks back to the body. The pet window carries `WS_EX_TOOLWINDOW + WS_EX_NOACTIVATE`, so it **does not appear in the taskbar / ALT-TAB** — only the main window does. The worker is spawned with `CREATE_NO_WINDOW` (no console flash); the window is created hidden and only shown after the page is ready and the Region is in place, so a cold start never flashes a white box.

**Process lifecycle** (single-instance applies to the main app only — the worker is not an instance): in Task Manager you should normally see **one main app (two same-named processes under onefile: bootstrap + main) + one worker (its command line carries `--pet-worker`)**. If the pet process crashes, the main app restarts it (after 3 consecutive crashes it gives up — no pet, but the main app keeps running). When the main app exits or crashes, the worker follows via socket EOF plus parent-PID polling, leaving no orphan. On startup the main app cleans up stale workers of the same exe (only `--pet-worker` processes whose parent is not itself — never other programs). On exit it waits for the worker to quit (2s timeout, then force-kill).

**Toggle**: the card's "桌宠" submenu has two entries, **桌宠模块** and **显示桌宠** — if the pet is hidden from its own right-click menu ("显示/隐藏"), either of these (or the tray) brings it back without relaunching the exe or toggling the module. The pet's own right-click menu is **trimmed to "显示/隐藏 + 极简模式"** for now (to exercise the animations and hooks); the rest (do-not-disturb / meeting / bubble / auto-pop / module / quit) will be added back later. Check states are stored under the `pet` key of `%LOCALAPPDATA%\Splitflap-quote\settings.json`. While the menu is open, clicking outside / anywhere on the desktop, pressing Esc, or right-clicking again closes it without performing any action; closing it by clicking the desktop never minimizes the card to the tray and never triggers a pet interaction. Once minimized to the tray, the tray menu also has "桌宠：显示/隐藏".

**States** (rhythm parameters live in `pet/config.py` and can be overridden by `pet` in `settings.json`):

| Market event | Pet state |
|---|---|
| Calm quotes | idle |
| Fetching quotes | thinking |
| Two refreshes within 10s (switching symbols) | working |
| Market open / you are editing the watchlist | editing |
| Down more than 2% | approval |
| Down more than 5% / quote fetch failed | error |
| Up more than 3% | success |
| Market closed; or idle 60s → drowsy 20s → asleep | sleeping |

A single click plays the original click-left / click-right reaction (depending on which half you hit); three clicks within 1.5s make it annoyed; a double click plays `double`; dragging switches to `react-drag` (squinting `> <` with a dangling leg). Circling the mouse 5 full turns within 3 seconds makes it dizzy for 6s (slow turns, restarting after a pause and back-and-forth wiggling do not count; the logical state is unchanged, with a 7s cooldown). The eyes follow the mouse (offsets are in SVG user units, max 3, with the body and ground shadow following at 0.33 / 0.3); breathing and blinking come from the SVG's own animation. Hovering shows a hand cursor, pressing switches to a move cursor.

**Idle animations**: the base idle frame sits for 10s, then one of the original idle animations plays at random (look 6.5s / bubble 13.5s / reading 14s) and it returns to the base frame. Only the picture changes, not the logical state; eye tracking, breathing and blinking keep working, and alerts interrupt at any time. The bubble frame is mirrored when the pet sits on the right half of the screen.

**While the mouse is moving**: the eyes keep tracking and **no automatic expression changes happen** — random idle animations, easter eggs and dozing do not start, and a random idle animation that is already playing is interrupted back to `follow`; they resume 1.2s after the mouse stops. Spin-dizzy, click / double-click, the bubble and mini unlock take priority over following.

**Bubble**: hidden by default — state changes only update the text. Click the pet to show the current bubble; clicking again, clicking outside the bubble and the pet, or 4 seconds without interaction hides it. The pin 📌 at the right end of the bubble pins it (no auto-hide; the content still updates on state changes); click again to unpin. Important alerts (approval / error / threshold / trend signal) pop once and stay for 6 seconds; this can be turned off in the right-click "桌宠" submenu. The bubble has a **fixed width** (brief 248px on one line, detailed 320px on two lines, matching the original's width): long text is truncated with … instead of squeezing into a thin strip, and neither the position nor the size changes with the text. **It appears below the pet with a white background and dark text**, 6px corners, a very faint thin outline, a small tail pointing up at the pet, and clearance for the pin on the right.

**Rendering vs. hit-testing are separate**: the window's render region is the whole SVG element box plus margin, so overflowing animation (question marks, stars, accessories, the peek wave) is **not clipped**; the hit rectangle is still the actual content bounding box (like the original, so transparent margins are not clickable).

**Mini / edge snapping** (menu-controlled only — dragging to an edge in the normal state does **not** snap): turning on 极简模式 makes the pet **slide smoothly** from where it is to the nearer edge (left half → left, right half → right, playing `mini-enter` on the way), then it sits cropped **at the same size** (the original's `offsetRatio 0.486`, no scaling, no bubble). The snapped state defaults to the "reaching out" mini-idle; task expressions (mini-typing / mini-alert / mini-happy / mini-sleep) only appear when a task event actually fired. Moving the mouse near the snapped position makes the pet **peek out** with a wave + blink (`mini-peek`); without a click it retracts after a few seconds. **Clicking the mini unlocks it and slides back to the position it had before mini was turned on** (not to the screen centre); it never re-snaps unless you turn 极简模式 on again.

**Events**: quote refreshes, threshold crossings, trend-signal flips and market-state changes emit internal events that the pet subscribes to:

```json
{ "type": "quote.threshold", "message": "⚠️ 贵州茅台 -5.50%", "symbol": "sh600519", "ts": 1766620800.0,
  "level": "error", "data": { "icon": "🚨", "name": "贵州茅台", "price": "1410.00", "pct": "-5.50%" } }
```

`type`: `quote.refresh.start` / `quote.refresh.ok` / `quote.error` / `quote.threshold` / `signal.flip` / `market.state` / `user.edit`. `level` (optional): `info` / `warn` / `error` / `success`; `data` (optional): fields used by the bubble templates. Thresholds and signals are de-bounced: one event per level, re-armed only after the value falls back and crosses again.

**Local receiver (off by default)**: set `pet.sink_port` in `settings.json` to a port (>0) to start it. It listens on `127.0.0.1` only; `POST` one JSON event like the above to drive the pet (64KB body limit, unparsable payloads are dropped). There is no UI and **no authentication** — binding to `127.0.0.1` is the only protection, so any process on the same machine can drive the pet; leave the port unset to keep it off (the default).

```bash
curl -X POST 127.0.0.1:8765 -d '{"type":"quote.threshold","message":"⚠️ 茅台跌破 1500","symbol":"sh600519","level":"warn"}'
```

**Original animation overrides**: on startup the pet process loads the original's "export animation overrides" JSON via `pet.overrides` (the latest `clawd-animation-overrides-*.json` on the Desktop, or a path given by `pet.anim_overrides_file` in `settings.json`). It applies `themes.clawd`'s `states` (state frames), `reactions` (click/double-click/drag frames + durations), `idleAnimations` (idle frames + durations), `timings.autoReturn.dizzy` (dizzy duration) and `wideHitboxFiles`; other original fields (transitions, preview posters) have no pet equivalent and are ignored. The file you saved is currently empty (`themes: {}`), so nothing is overridden yet — the loader is in place and takes effect once you fill it in.

**Swapping the character**: put SVGs in any directory and change `theme` (`dir` / `frames` / `mini` / `idle_animations` / `reactions`) in `pet/config.py`, or write `pet.theme` in `settings.json`. The bundled Clawd assets are the **unmodified clawd-on-desk SVGs**: breathing, blinking, arm movement and the per-state vignettes all come from the `<style>` embedded in each SVG; the pet only swaps frames, translates `#eyes-js` / `#body-js` / `#shadow-js` (eye tracking) and measures the hit rectangle (the original's `hitBoxes`). Rhythm parameters (idle animation durations, reaction durations, the mini `offset_ratio`, the eye `max_offset`) are taken from the original `themes/clawd/theme.json`. See `pet/assets/clawd/ASSETS-NOTICE.md`.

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

## License

[MIT](LICENSE) © 2026 Tuus-Ai

The desktop-pet module's **code** (`pet/`, `tools/`, and the pet hooks in the main program) is MIT as well: its behavior design (state set, switching rhythm, eye tracking, theme parameters) was informed by [clawd-on-desk](https://github.com/rullerzhou-afk/clawd-on-desk) (AGPL), but the code is an independent implementation and none of its source was copied.

The bundled **Clawd SVG assets and the animation styles embedded in them** come straight from the clawd-on-desk repository; the character is © Anthropic / its original authors. They are **not covered by MIT**, and this is an unofficial fan project with no affiliation or endorsement from Anthropic. The repository ships Clawd only — no Calico / Cloudling or other characters — and `tools/strip_svg.py` writes its style-stripped variants to `pet/assets/clawd-static/` so it never overwrites the runtime assets. See `pet/assets/clawd/ASSETS-NOTICE.md`.

---

<p align="center">
  Author: <a href="https://github.com/Tuus-Ai">Tuus-Ai</a> · More projects: <a href="https://github.com/Tuus-Ai">github.com/Tuus-Ai</a>
</p>
