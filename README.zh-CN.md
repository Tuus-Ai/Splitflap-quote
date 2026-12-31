<p align="center">
  <img src="assets/hero.png" width="880" alt="Splitflap-quote：把行情钉在桌面角落，价格像机场登机牌一样翻">
</p>

<h1 align="center">Splitflap-quote</h1>

<p align="center">
  <em>把行情钉在 Windows 桌面角落的小窗。</em>
</p>

<p align="center">
  <a href="README.md">English</a> | <b>简体中文</b>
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
    <img src="https://img.shields.io/badge/%E5%B0%8F%E7%BA%A2%E4%B9%A6-Tuus-FF2442?style=flat-square" alt="小红书 Tuus">
  </a>
  <a href="https://dev.to/tuusai/i-built-a-split-flap-stock-ticker-that-lives-in-the-corner-of-my-windows-desktop-1da" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/DEV.to-Article-0A0A0A?style=flat-square&logo=devdotto&logoColor=white" alt="DEV.to article">
  </a>
</p>

> **本工具只展示行情，不提供任何投资建议。** 数据来自公开接口，可能有延迟，请以交易所和券商的正式数据为准。

> **v2.0 全面更新**
>
> **新增：圣诞限定皮肤**（右键菜单 → 皮肤 → 圣诞限定 / 默认）—— 松绿 + 暖金 + 奶油白配色，**不改红涨绿跌**；搜索框上方松枝 + 暖金细带、右上小圣诞树、左上角裸眼 3D 圣诞帽、`LIVE` 小鹿头 + 鹿角、`BREAK` 暖金小灯点、松绿 / 暖金票根选中态、翻牌金线与渐变、图表暖金点缀；迷你胶囊和托盘同步；雪花飘落**默认关**。详见 [圣诞限定皮肤（可选）](#圣诞限定皮肤可选)。
>
> **趋势叠加最终形态**（右键菜单 → 趋势叠加，三个开关）—— `显示趋势信号`（filter 虚线 + BUY / SELL，按周期自动切默认档：日K 12/2.0 · 周K 16/2.5 · 月K 12/1.8，标签防挤）；`趋势丝带`（默认关，开启时**自动隐藏 MA5/20/60，改用 ALMA32**，周K / 月K 数据够时再叠 ALMA128，图例同步切换）。详见 [趋势叠加（趋势信号）](#趋势叠加趋势信号)。
>
> **v1.27 起延续的重点**：自选每行 **实时价格 / 涨跌额 / 涨跌幅%**（15s 刷新）；主卡片涨跌幅下方、迷你胶囊、托盘悬浮都显示**涨跌额**；分时图 **VWAP 均价线**；自选配置固定存 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（关机 / 更新不丢，旧位置自动迁移）；修复首次双击打开时白框一闪；所有价格显示统一按品种小数位格式化（ETF 3 位 / 指数 2 位 / A 股 2 位 / 港股 3 位）。

---

## 快速开始

[**前往 Releases 下载最新版**](https://github.com/Tuus-Ai/Splitflap-quote/releases/latest) → 下载附件 `Splitflap-quoteV2.0.exe`（约 31 MB），双击运行。不需要装 Python。

系统要求：**Windows 10 / 11**（64 位）。

> **首次运行会弹 SmartScreen「未知发布者」** —— exe 未做代码签名（个人项目），点 **更多信息 → 仍要运行** 即可。

---

## 功能特性

- **翻牌价格**：A 股 / 港股 / 美股，红涨绿跌，统一小数位与货币单位
- **五种周期 + 图表**：分时 / 5 日 / 日 K / 周 K / 月 K；MA 5 / 20 / 60、VWAP 均价线、十字线、趋势叠加（趋势信号 / ALMA 丝带）
- **搜索与自选**：名称或代码搜索换股；自选最多 20 只，每行实时价 / 涨跌额 / 涨跌幅
- **多市场**：交易时段与倒计时、自动休市日、量比；亮 / 暗主题、圣诞限定皮肤
- **窗口形态**：贴顶收成迷你登机牌、拖下最小化到托盘、单实例
- **可选桌宠（默认关）**：Clawd 跟着行情换状态，可拖拽、贴边极简、睡眠 / 免打扰 / 会议、气泡、主题与装扮接口、本地 HTTP 钩子
- **只读行情**：数据来自公开接口，不荐股、不预测、不承诺收益

完整功能说明：[docs/guides/features.zh-CN.md](docs/guides/features.zh-CN.md)

---

## 登机牌式翻牌价格

<p align="center">
  <img src="assets/hero.png" width="880" alt="价格不是普通数字，是一格一格翻的翻页牌：每个数字占一格，中间一道横缝，像机场的登机牌">
</p>

价格不是普通数字，是一格一格翻的翻页牌（split-flap）—— 每个数字占一格，中间一道横缝，像机场的登机牌。

红涨绿跌。小数位用弱一档的同色系区分，一眼看出价格精度到哪一位。

所有价格显示都走同一个小数位规则（**ETF 3 位、指数 2 位、A 股 2 位、港股 3 位**；优先按行情接口返回的原始小数位，缺失时按品种兜底）：主价格、昨收 / 今开 / 最高 / 最低、分时均价与右上角「均」、底部 `max` / `min`、十字线悬浮气泡、自选列表的现价和涨跌额都保持同一精度；涨跌幅固定 2 位百分比。

价格单位自动标注：指数 `POINT`、A股 `CNY`、港股 `HKD`、美股 `USD`。

---

## 完整卡片

<p align="center">
  <img src="assets/card-dark.png" width="420" alt="展开态完整卡片：顶栏搜索、名称代码、翻牌价格、涨跌幅、昨收今开最高最低、周期切换、分时图、自选列表">
</p>

一个窗口看完一只标的：名称、代码、状态（`LIVE` / `BREAK` / `CLOSED` / `PRE` / `AH`）、所属市场与交易时段、距开盘/收盘倒计时、翻牌价格、涨跌幅 + 涨跌额、昨收 / 今开 / 最高 / 最低、周期切换、走势图、自选列表。

### 亮色主题

<p align="center">
  <img src="assets/card-light.png" width="420" alt="亮色主题：右键菜单一键切换，自选、搜索、托盘都跟着走">
</p>

右键菜单切换亮 / 暗。深色护眼，浅色投屏。

---

## 搜索换股

<p align="center">
  <img src="assets/search.png" width="420" alt="顶栏输入框敲「平安」就出平安银行，敲「600519」也行；下拉候选名称靠左、代码靠右">
</p>

双击顶栏搜索框进入输入。名称和代码都认 —— `平安` / `601933` / `sz000001` 都能敲。

边敲边出候选，名称靠左、代码靠右。**↑ / ↓** 选，**回车** 切换，**Esc** 收起。提交后输入框自动清空，接着输下一只。

---

## 五种周期 + 均线

<p align="center">
  <img src="assets/periods.png" width="880" alt="左：分时图；右：日K 叠加 MA 5/20/60 三条均线（蓝 / 橘黄 / 紫）">
</p>

分时 / 5日 / 日K / 周K / 月K。分时图带 **VWAP 均价线**；日K 及以上叠加 **MA 5 / 20 / 60** 三条均线（蓝 / 橘黄 / 紫），左上角有图例；还能在右键菜单里打开 **趋势叠加**（趋势线 + BUY / SELL，见下方）。

**滚轮缩放 K 线根数**，20 ~ 300 根。切到哪个周期，下次打开还停在哪儿。

---

## 趋势叠加（趋势信号）

v2.0 定型的重点功能：在日K / 周K / 月K 图上叠加一条自适应滤波趋势线，并在趋势翻转的位置标出 **BUY / SELL**。参考 TradingView 脚本 Trend SS (TSS) 的核心逻辑做精简实现，**只在本地计算、不发网络请求**。

**入口**：右键菜单 → **趋势叠加**，三个开关；**默认只开「显示趋势信号」**，趋势丝带默认关（ALMA 默认勾选，但只在丝带开启时生效）；只在日K / 周K / 月K 生效（分时 / 5日不显示，避免闪烁）。

- **显示趋势信号**（默认开）—— 自适应滤波趋势线（filter，**低饱和青 / 灰虚线**，跟 MA 实线区分）+ 翻转时的 **BUY / SELL** 小标签（BUY 绿、在 K 线下方；SELL 红、在上方）。标签按趋势幅度自动留 6~8px 间距，贴顶时 SELL 挪到前一根 K 线正上方。
- **趋势丝带**（默认关）—— 14 条不同周期的 ALMA（8 ~ 56）取上下包络，做成**分时图那样的「上沿线 + 向下渐变面积」**：上涨段**紫蓝** / 下跌段**绿**，画在蜡烛后面。**开启时自动隐藏 MA 5/20/60，改用 ALMA 均线替代**（见下），图里永远只有一套均线 + 一条趋势带。
- **ALMA 均线（丝带开启时替代 MA）**（默认勾选）—— 丝带开时：关掉 MA5/20/60，画 **ALMA Medium (32/0.8/5)** 一条（暖金 / 深金），周K / 月K 数据足够时再叠 **ALMA Long (128)**（冰蓝灰，数据不足就不画，避免半截线）；左上角图例同步从 `MA5 MA20 MA60` 换成 `ALMA32` / `ALMA128`。关掉丝带后自动恢复 MA、隐藏 ALMA；取消勾选则丝带模式下不画 ALMA。

**按周期自动切默认档**：同一套趋势信号，日K / 周K / 月K 默认用不同的触发参数（平滑长度 / 幅度倍数），按各自周期校准——日K 降敏、周K 过滤小波动、月K 兼顾 3–5 年月K图的早期可用性；`compute_trend()` 按当前周期自动读取 `TREND_PARAMS`，无需手动设置：

| 周期 | 平滑长度 | 幅度倍数 | 默认档说明 |
|---|---:|---:|---|
| 日K | 12 | 2.0 | 沿用日K降敏档，翻转次数明显减少 |
| 周K | 16 | 2.5 | 比日K更钝，过滤周线级别小波动 |
| 月K | 12 | 1.8 | 窗口缩短到 12，3–5 年月K图前 11 根后就能出信号；240 根月线约 18 次信号（平均约 13 个月一次） |

同时如果两个 BUY / SELL 标签水平距离太近，后一个会自动跳过，不会糊成一串小贴纸；标签还会避开左上角 **MA / ALMA 图例区**：重叠时直接下移到图例下方（不再排在图例同一行，避免看起来像图例多了一项）。BUY / SELL 标签两套主题统一成「同色系底 + 同色字」：浅色主题**浅底深字**、深色主题**深底亮字**，两边对比度一致。

**简单原理**：

1. 先算价格波动幅度（相邻收盘涨跌的绝对值）的 ALMA 平滑，得到一段「自适应幅度」；
2. filter 线只在收盘价偏离超过该幅度时才跟着走，否则保持不动 —— 小波动被过滤掉，大波动才确认方向；
3. 过滤后的线往上走记为上升趋势、往下走记为下降趋势；方向由降转升时标 **BUY**，由升转降时标 **SELL**；
4. 信号按「收盘确认」：最后一根未收盘 K 线不画信号，避免盘中闪烁；数据不足时自动不显示。

开关切换后立即重绘；只在数据更新时重算（有缓存，不卡界面）。

> 趋势信号仅为基于价格变化与 ALMA 平滑的指标演示，不构成任何投资建议。

---

## 十字线

<p align="center">
  <img src="assets/crosshair.png" width="420" alt="鼠标划过图表出十字线 + 气泡，显示那一刻的时间和价格">
</p>

鼠标划过图表，十字线跟着走，气泡给出那一刻的时间和价格。从开盘到收盘都有。

底部常驻当天最高 / 最低，振幅不用算。

**分时图带一条均价线（VWAP）**：按成交量加权，浅色 `#4A6FA5` / 深色 `#6B9BD2`，比主行情线细一档、透明度略低（退到辅助位置）。右上角标注当前均价，颜色跟均线一致（跟 K 线 MA 图例一个套路）。

---

## 自选

卡片底部显示 3 行自选，内部最多存 **20 只**。每行显示名称 + 代码 + **当前价格** + **实时涨跌额 / 点数** + **涨跌幅（相对昨收）**，涨红跌绿，跟主行情一样。

- **滚轮**在自选区翻页；也可以 **↑ / ↓** 翻
- 右上角显示 `1-3/10` 这样的位置：当前显示第几到第几 / 共几只
- 单击自选行 → 切成当前标的
- 右键 → 把当前标的加入/移出自选
- 已满 20 只时会提示；新增的追加在末尾（不挤掉前面的），并自动滚到它
- 右键菜单 **「编辑 watchlist.json」** 用系统编辑器打开配置文件；改完点 **「重新加载自选」** 不用重启（**建议改前先关掉小窗**，或改完重新加载，避免文件被占用）
- 在搜索框里搜到的标的，如果已在自选里 → 会自动滚到它并提示「已在自选」

---

## 贴边收成迷你登机牌

<p align="center">
  <img src="assets/capsule.png" width="880" alt="拖到屏幕上边松手，收成一块迷你登机牌，与展开版同宽，只是下面收起来">
</p>

拖到**屏幕上边**松手 → 收成一块迷你登机牌。它是展开版的顶部裁切（同一套渲染），所以字体、字重、格宽、数字位数、货币标签位置**完全一致**；宽度也相同，吸附时只有高度变化，视觉不跳变。

沿顶边可横向拖动，点一下展开回完整卡片。

**左右边不吸附** —— 窗口停在松手的位置。

---

## 系统托盘

<p align="center">
  <img src="assets/tray.png" width="820" alt="拖到屏幕下边或点击窗口外 → 最小化到托盘，只留一个图标，悬浮显示名称 + 价格 + 涨跌额 + 涨跌幅">
</p>

往下拖，或**点击窗口其他位置** → 最小化到托盘。只留一个图标，悬浮显示「名称 价格 涨跌额 涨跌幅」。

**怎么找回窗口**：**左键单击**托盘图标 → 恢复显示（双击也行）；**右键** → 菜单（恢复显示 / 退出）。也可以用 `--symbol` 再启动一次，单实例会把它唤回前台。

---

## 圣诞限定皮肤（可选）

右键菜单 → **皮肤** → **圣诞限定**（另一个选项是「默认」）。只换配色 token 和几个装饰点，**红涨绿跌、趋势信号、BUY/SELL、自选三列都不变**：

- **票根结构**：去掉贯穿顶边 / 左边的长线，左上角改成一枚 24px **短 L 形角标**（暖金 / 松绿低透明度）；展开态左右边缘中部各一个半圆**票根缺口**（r=5px，透明色键镂空，不碰翻牌格与自选）；自选区上方用**淡虚线 + 小圆孔**做撕线分隔。
- **顶部标识**：右上角一颗**小圣诞树线稿**；名称代码旁一颗小雪花；四角淡雪 + 边缘极淡小点。
- **深色主题**：卡片底深松绿灰；翻牌格**深松绿灰 + 底部极淡松绿渐变 + 上/下沿暖金线**（数字颜色不动）；卡片细暖金边；当前周期选中项**松绿底 + 暖金字**；自选当前行松绿底 + 左侧松绿竖线（票根标记）。
- **浅色主题**：卡片底**奶油白**；翻牌格**暖米白 + 浅金描边 + 底部奶油渐变**；选中项松绿底 + 奶油白字；自选当前行浅松绿底 + 左侧暖金竖线；自选行红绿数字加深约 7%，BUY/SELL 标签文字也更深。
- **状态点**：`LIVE` 的点在圣诞皮肤下换成**小鹿头 + 鹿角**（暖金 / 松绿）；`BREAK` 变暖金小灯点；`CLOSED / PRE / AH` 仍保持灰。
- **图表**：分时下跌面积偏松绿、均价线改**淡暖金**、零轴虚线与十字线带一点暖金；趋势、MA、BUY/SELL 语义不变。
- **胶囊 / 托盘**：迷你胶囊保持紧凑（不加缺口、不加左侧长线），只带上边线、翻牌金线、圣诞树、状态点；托盘图标头像右上角叠同一棵小圣诞树。
- **左上角「裸眼 3D」**：展开卡片和迷你胶囊的左上角各有一顶**歪戴的圣诞帽**（红帽身 + 白绒边 + 白绒球），画在圆角遮罩之后，越过圆角边框（胶囊里缩小一档，不压名称）。
- **雪花飘落**：子菜单单独开关，**默认关**；开启后 16 片只落在左右边缘带（不进价格 / 图表中心），4 颗稍亮 + 12 颗极淡，极慢漂移；最小化到托盘 / 切回默认皮肤自动停。
- 皮肤 / 雪花记在 `%LOCALAPPDATA%\Splitflap-quote\settings.json`，切回「默认」一键还原。

---

## 交互一览

| 状态 | 操作 | 行为 |
|---|---|---|
| 展开态 | 点窗口外任意位置 | 最小化到托盘 |
| | 拖到屏幕上边 | 收成迷你登机牌 |
| | 拖到屏幕下边 | 最小化到托盘 |
| 胶囊态 | 点窗口外 | 不处理 |
| | 单击胶囊 | 展开成完整卡片 |
| | 沿顶边拖动 | 滑动 |
| 托盘 | 左键单击 / 双击图标 | 恢复显示 |
| | 右键 | 菜单（恢复显示 / 退出） |
| | 再次启动 exe | 单实例唤回已有窗口 |

**其他操作**：拖动卡片移动窗口 · 双击搜索框换股 · 单击周期按钮切换 · 滚轮缩放 K 线 · 自选区滚轮 / ↑↓ 翻页 · 单击自选行切换 · 右键菜单（主题 / 自选增删 / 编辑 watchlist.json / 重新加载自选 / 趋势叠加 / 托盘 / 退出）

**单实例**：重复双击 exe 不会开出多个窗口，第二次启动会把已有窗口唤回前台。

---

## 多市场

| 市场 | 格式 | 例子 |
|---|---|---|
| 上交所 | `sh` + 6 位 | `sh600519`（贵州茅台） |
| 深交所 | `sz` + 6 位 | `sz000001`（平安银行） |
| 港股 | `hk` + 5 位 | `hk01810`（小米集团） |
| 美股 | `us` + 代码 | `usAAPL.OQ` / `usIXIC`（纳斯达克） |

个股、ETF、指数都支持。不确定代码时直接搜名称（中文或英文都行），候选列表会给出正确格式。

### 多市场状态与倒计时

状态胶囊左侧会显示当前标的所属市场、交易时段和倒计时，例如 `A股 · 早盘 · 03h43m   LIVE`：

- **A股**：未开盘 / 盘前 / 早盘 / 午休 / 午盘 / 已收盘 / 休市
- **港股**：未开盘 / 盘前 / 早盘 / 午休 / 午盘 / 盘后 / 已收盘 / 休市
- **美股**：盘前 / 盘中 / 盘后 / 已收盘 / 休市（按美东时间 + 夏令时自动换算）

状态与倒计时每 15 秒自动校准；跨时段（如午休→午盘、收盘→次日开盘）会自动重绘并刷新行情。**自选列表里非 LIVE 的标的自动淡化**，突出正在交易的品种。

展开卡片最底部的页脚在「成交额 · 换手」之后显示 **量比**（仅 A 股 / ETF 等腾讯行情提供该字段的品种；港股 / 美股接口没有对应字段时自动隐藏）。

### 休市日（自动按年抓取）

周末自动休市；法定节假日**默认自动维护，不需要手动填写**：

- **A 股**：逐年抓取 timor.tech 的中国法定节假日（只取 `holiday=true` 的工作日，周末本来就不交易）
- **港股**：抓取香港政府 1823 官方公众假期 JSON（按工作日）
- **美股**：按 NYSE 规则本地计算（New Year / MLK / Presidents / Good Friday / Memorial / Juneteenth / Independence / Labor / Thanksgiving / Christmas，含周末补休；不联网）

抓取结果缓存在 `%LOCALAPPDATA%\Splitflap-quote\holidays-cache.json`（当前年 + 下一年；24 小时内不重复请求，后台线程执行、不阻塞启动；断网时沿用旧缓存）。休市日状态显示 `休市`，倒计时会跳过周末和休市日（连续假日也一起跳过）。

当前只支持**整日休市**；美股不含半日市（early close），交易所临时休市公告也不会自动生效。

---

## 数据源

全部使用**免费公开接口**，不需要 API key、不需要注册。

> 所有接口均为公开免费源，**仅供个人学习与桌面展示**；请勿用于交易决策或高频抓取。

| 数据 | 来源 |
|---|---|
| A股 / 港股 / 美股 实时行情 | 腾讯 `qt.gtimg.cn` |
| A股 / 港股 / 美股 分时、5日分时 | 腾讯 `web.ifzq.gtimg.cn` |
| A股 / 港股 / 美股 K 线（日/周/月） | 腾讯 `web.ifzq.gtimg.cn`（前复权） |
| **美股分时 / 5日分时** | 新浪 `stock.finance.sina.com.cn` |
| 名称 / 代码联想搜索 | 腾讯 `smartbox.gtimg.cn` |
| A 股法定休市日 | timor.tech `api/holiday/year/{year}` |
| 港股公众假期 | 香港政府 1823 `www.1823.gov.hk/common/ical/en.json` |
| 美股休市日 | 本地按 NYSE 规则计算（不联网） |

**为什么美股分时用新浪**：腾讯的分钟端点对美股只返回空数据，新浪是唯一有多日分时的免费源。新浪的 1 分钟源对 `.INX` / `.DJI` 返回 2020 年的僵尸数据，所以统一用 5 分钟粒度。

---

## 从源码运行

需要 Windows + Python。**开发和测试环境是 Python 3.13**；代码没用 3.10+ 的专属语法，理论上 3.10+ 都能跑，但没在更低版本上验证过。

> 官方 exe **未做代码签名**，所以首次运行会弹 SmartScreen。自己从源码打包可以避免这个问题（本地构建的文件不会被标记为「未知发布者」）。

```bash
pip install -r requirements.txt
python splitflap_quote.py

# 可选参数
python splitflap_quote.py --symbol sh600519        # 启动时显示的标的
python splitflap_quote.py --watchlist sh000001,sz399001,hk00700
python splitflap_quote.py --debug                  # 打印渲染诊断信息
python splitflap_quote.py --dump-render out.png    # 只渲染一张卡片后退出（自检用）
```

### 打包

```bash
pip install pyinstaller
powershell -ExecutionPolicy Bypass -File .\build.ps1
# 产物：dist\Splitflap-quoteV2.0.exe + dist\pet-electron\（桌宠子应用）
```

> 打包前先关掉正在运行的小窗 —— exe 被占用时 PyInstaller 会写到一半失败。

桌宠子应用（`cd pet-electron && npx electron-builder --win dir`）产出 ~280 MB：已只保留 `zh-CN` / `en-US` 两个 locale
（其余 53 个 .pak 共 49 MB 不打包），并在 `after-pack` 里删掉桌宠用不到的运行时文件（`ffmpeg.dll` 媒体解码、
`dxcompiler.dll` D3D12 着色器、`electron_wer.dll` 崩溃上报、Chrome 浏览器 UI 的两个 .pak，约 28 MB）。
保留 `vulkan-1.dll` / `vk_swiftshader.dll`（显卡异常时的软件渲染回退）与 `d3dcompiler_47.dll`（ANGLE D3D11 需要）。
>
> 主 exe 只含 Python 代码；桌宠渲染是**独立 Electron 子应用**（`pet-electron/`，electron-builder 产物），
> 由 `build.ps1` 顺带拷到 `dist\pet-electron\`。桌宠子应用的打包：
>
> ```bash
> cd pet-electron
> npm install                                   # 需要时（electron 下载走 npmmirror 镜像，见下）
> npx electron-builder --win dir                 # 产物 pet-electron/dist/win-unpacked/
> ```
>
> **分发**：`dist\Splitflap-quoteV2.0.exe` 和 `dist\pet-electron\` 要**放一起**（同一目录，子目录名必须是
> `pet-electron`，主程序按这个路径 spawn `SplitflapPet.exe`）。Electron 运行时约 300MB（`win-unpacked`
> 整目录），主 exe 十几 MB。首次运行无需联网、无需装 WebView2 之外的任何运行时（Electron 自带 Chromium）。

### 重新生成 README 素材

```bash
python tools/make_readme_assets.py
```

---

## 桌宠（可选）

一只 Clawd 趴在桌面角落跟着行情换状态。**默认关闭**，关着时程序行为和原来完全一样。

![状态切换](docs/pet/states.gif)
*行情事件驱动状态：thinking → working → editing → approval → success → error → sleeping（按优先级与最短显示时长切换）*

### 功能一览

| 能力 | 说明 |
|---|---|
| 状态机 | 8 个状态 + 优先级 + 最短显示时长，行情事件驱动（见下文「状态机」） |
| 交互 | 单击 / 连点三次 / 双击 / 拖拽 / 转圈眩晕 / 悬停探头 |
| 极简 | 蟹步贴边、贴左侧整体镜像（招手手朝屏内）、静止朝屏内、平移看移动方向 |
| 睡眠 / 免打扰 / 会议 | 空闲睡眠序列、DND 直接睡并屏蔽事件、会议隐藏 30 分 / 1 / 2 小时 |
| 气泡 | 简略 / 详细 / 隐藏，📌 钉住，重要提醒自动弹 6 秒 |
| 位置记忆 | `pet.pet_pos`，重启恢复并收进主屏 workArea |
| 本地 HTTP 钩子 | `pet.hook_port` + `POST /state` 驱动（可选，默认关） |
| 主题 / 装扮 | `theme.json` + `assets/<主题>/`，换主题不改代码，预留 accessories 层 |

### 演示

| | |
|---|---|
| ![眼睛跟随](docs/pet/eye-follow.gif)<br>*眼睛跟随鼠标 + 眨眼；停手后播空闲随机动画* | ![气泡](docs/pet/idle-bubble.gif)<br>*气泡：单击显示 → 📌 钉住（不收起）→ 取消钉住 → 自动收起* |
| ![拖拽](docs/pet/drag.gif)<br>*拖拽：挤眼 `> <` + 晃腿，松手回到 idle* | ![转圈眩晕](docs/pet/dizzy.gif)<br>*转圈眩晕：3 秒内 5 圈 → 5.5 秒螺旋眼 + 金星* |
| ![极简吸附](docs/pet/mini-snap.gif)<br>*极简：蟹步 → 抛物线跳出 → mini-enter → 贴边* | ![极简探头](docs/pet/mini-wave.gif)<br>*探头：悬停招手眨眼，移开缩回；睡着不招手不探头* |
| ![睡眠与免打扰](docs/pet/sleep-dnd.gif)<br>*idle → 打哈欠 → 打盹 → 倒下 → 睡 → 点击醒；DND 直接睡 / 关闭播 wake* | ![桌宠菜单](docs/pet/context-menu.png)<br>*主卡片右键「桌宠」级联菜单* |

### 架构

**纯 Electron 桌宠**：桌宠本体（状态机 / 窗口 / 交互 / 坐标）全部在独立 Electron 子应用 `pet-electron/`。

- **Python 主程序**只做两件事：**事件源**（行情刷新 / 阈值 / 信号 / 市场状态 → `emit`）和**菜单设置下发**
  （本地 IPC，`127.0.0.1` 一行一 JSON：`{t:'ev',...}` 事件 / `{t:'cfg',...}` 设置）。
- **Electron 管全部**：状态机（优先级 / 时长 / 睡眠 / DND）、双窗口、拖拽、极简相位机、眼睛跟随、气泡、眩晕、
  位置记忆、会议隐藏 / 恢复、本地 HTTP 钩子。窗口 / 坐标 / DPI / 屏幕判定全在 Electron 内同源（screen API，DIP 统一），
  无跨进程状态 / 坐标 / 命中对账。
- **窗口**：`transparent + frame:false + alwaysOnTop + skipTaskbar + focusable:false` 的真逐像素透明分层窗口
  （无白矩形、无黑框、不进任务栏 / ALT-TAB、不抢焦点）。
- **双窗口**：渲染窗永久 `setIgnoreMouseEvents(true)` 只显示；输入窗 hitWin = **本体包围盒**（transparent + setShape，
  按当前状态 / 气泡扩展）接收 pointer 事件。**所有钳制 / 贴边 / 展开落点 / 位置记忆都作用于 hitWin**，渲染窗只同步
  （= hitWin 位置 + 固定渲染偏移）。命中只算角色本体（身体 / 手脚 / 眼睛，来自主题 `hitBoxes`）：working 的电脑 /
  代码窗、问号、金星、眩晕星、探头外溢、气泡都**点不到、不变手型、不开始拖拽**；只有 wide 命中框（error / notification）放宽。
  渲染区域是整窗，动画外溢不被裁。
- **拖拽**：按下记锚点（光标相对 hitWin 偏移），每帧 hitWin = 光标 − 锚点（绝对锁，1.5 DIP 死区）；拖拽中不 clamp，
  松手才钳制到主屏 workArea 四边对称。空白角点击落到后方桌面图标 / 窗口；悬停 `cursor:grab`、按住 `grabbing`；
  物理按键看门狗（GetAsyncKeyState，真实按键按住才武装）兜底 pointerup 丢失。
- **单屏锁定**：判边 / 钳制 / 贴边 / 位置记忆全用主屏 workArea；吸附线 = 本体贴边 ±30 DIP。
- **开发模式**：需要 `pet-electron/node_modules` 里的 Electron（`cd pet-electron && npm install`，下载走
  `ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/`）；没有 Electron 时桌宠不显示，主程序照跑。
- **进程生命周期**：正常是 1 个主程序（onefile 打包后 bootstrap + 主两个同名进程）+ 1 个 SplitflapPet.exe（带渲染 / GPU /
  网络等子进程）。Electron 崩了 → 主程序自动重启（连续 3 次放弃）；主程序退出 / 崩溃 → Electron 靠连接 EOF + 父进程 PID
  轮询跟着退出；启动时清理孤儿 Electron，不误杀正常子进程；退出时等 2 秒后强杀。启动 spawn 用 `CREATE_NO_WINDOW`。

### 状态机

规则在 `pet-electron/state.js`；节奏参数在 `pet/config.py`，可被 `settings.json` 的 `pet` 覆盖。

- **优先级**（高 → 低）：`error > approval > success > working > editing > thinking > idle > sleeping`
- **最短显示时长**（防闪切）：error 5s、approval 4s、success 3s、working / editing / thinking 1s、idle / sleeping 0.5s
  —— 状态至少显示这么久，低优先级事件才允许顶掉

| 行情事件 | 桌宠状态 |
|---|---|
| `quote.refresh.start`（拉取行情中） | thinking |
| `quote.refresh.ok`（行情平稳） | idle（+ 气泡文案） |
| 10 秒内连续 2 次刷新（连续换股） | working |
| 跌超 2% / 趋势信号翻转（`quote.threshold` warn / `signal.flip`） | approval |
| 跌超 5% / 行情获取失败（`quote.threshold` error / `quote.error`） | error |
| 涨超 3%（`quote.threshold` success） | success |
| `market.state` LIVE / `user.edit` | editing |
| `market.state` CLOSED；或空闲序列 | sleeping |

```
状态图（简）:
  event(error) ───────────────→ error 5s ──(transient 到期回落)──→ base
  event(approval/success) ───→ approval 4s / success 3s ──→ base
  event(thinking) ──→ thinking ─→ working(10s 内 ≥2 次) ─→ editing
  idle ──(60s)──→ yawn 3s ──→ drowsy 20s ──→ collapse 1.5s ──→ sleeping
  sleeping ──(点击/拖拽/事件 → wake 1.5s)──→ idle
  dnd 开 ──→ sleeping（跳过打盹；屏蔽事件）；dnd 关 ──→ wake 1.5s ──→ idle
```

- **睡眠序列（idle → 打哈欠 → 打盹 → 倒下 → 睡）**：idle 60s → yawn 3s → drowsy 20s → collapse 1.5s → sleeping；
  被叫醒（点击 / 按下拖拽 / 非 DND 事件）播 wake 1.5s。
- **睡着不响应鼠标活动**：睡着（以及打哈欠 / 打盹 / 倒下阶段）时鼠标移动、悬停都**不唤醒、不打断**，眼睛也不跟随；
  **只有点击 / 按下（拖拽起手）或非 DND 事件**才叫醒，之后才可拖动、眼睛恢复跟随。
- **收盘 = sleeping**：`market.state` CLOSED 直接进 sleeping（不走打哈欠序列）；所以收盘后极简贴边是 mini-sleep 造型 ——
  **不招手、悬停不探头**，点击才醒来。
- **DND（休眠 / 免打扰）**：跳过打哈欠 / 打盹直接 sleeping（极简里用 mini-enter-sleep 入场、落位 mini-sleep），并**屏蔽事件**；
  关闭 DND 时播 wake 1.5s 醒来。
- **空闲随机**：基础待机帧停 10 秒 → 随机播一个空闲动画（look 6.5s / 吹泡泡 13.5s / 读书 14s）→ 回基础帧；只换画面不改逻辑状态，
  重要提醒随时打断。靠屏幕右半边时泡泡帧镜像。
- **鼠标移动**：眼睛持续跟随，**不切自动表情**（随机 idle、彩蛋、打盹都不启动，正在播的随机 idle 立刻打断回 follow），
  停手 1.2 秒后恢复（睡着 / 打盹时除外）。转圈眩晕、点击 / 双击、气泡、极简解锁优先于跟随。

### 交互与气泡

- **单击**播 click-left / click-right，同时切换气泡；1.5 秒内连点三次会烦（annoyed）；**双击**播 double（问号）。
- **拖拽**换成 react-drag（挤眼 `> <` + 晃腿），光标停手 1.2 秒回落 idle 帧，再动马上切回。
- **转圈眩晕**：鼠标 3 秒内连续转够 5 圈才晕（慢转、停顿后重转、来回甩都不算），晕 5.5 秒（不改逻辑状态，冷却 7 秒）。
- **眼睛**跟着鼠标转（最大偏移 3，身体 / 地面阴影按 0.33 / 0.3 跟着挪），眨眼和呼吸是 SVG 自带动画；睡着时单击叫醒（播 wake）
  并显示「已收盘，睡觉」气泡。
- **气泡**：默认不显示，状态变化只更新文案。单击桌宠显示当前气泡；再单击、点气泡和桌宠之外、或 4 秒无操作自动收起。
  最右侧 📌 钉住（不再自动收起，内容照常更新），再点取消。重要提醒（approval / error / 阈值 / 趋势信号）自动弹一次并停留 6 秒，
  可在右键「桌宠」关掉（或开 DND / 会议模式）。**固定宽度**（简略 248px 一行、详细 320px 两行），超宽用 … 截断；显示在角色下方、
  白底深字，圆角 6 + 淡描边 + 小尾巴，右侧给图钉留白。

### 开关与位置记忆

- **开关**：所有功能在**主卡片右键「桌宠」级联**里（**桌宠本体不弹右键菜单**）：桌宠模块、显示桌宠、**极简模式 → 休眠（免打扰）→
  会议模式**（隐藏 30 分钟 / 1 小时 / 2 小时，隐藏 + 静默，显示剩余，到点自动恢复；提前结束后立刻恢复显示**并重新可点可拖**）、
  气泡（简略 / 详细 / 隐藏）、重要提醒自动弹。勾选态写进 `%LOCALAPPDATA%\Splitflap-quote\settings.json` 的 `pet` 键。
  缩进托盘后托盘菜单也有「桌宠：显示/隐藏」。
- **位置记忆**：窗口位置（普通 / 极简）在拖拽松手、平移结束、退出时写进 `pet.pet_pos`（逻辑像素），启动时恢复并收进主屏 workArea。

### 极简 / 吸附

两条进 mini 的路（菜单开关和拖边吸附**一致**，都落盘）：

1. **开「极简模式」**：换蟹步造型，0.12px/ms、ease-out 二次慢慢走向最近一边 → 25% 出屏点后 **350ms 抛物线跳全出屏**（弧峰 40px）
   → 停 300ms → 落到 mini 位 → **mini-enter 3.2s** → mini-idle。
2. **拖边吸附**：普通态拖拽允许把窗口拖出屏 25%，贴到 25% 出屏线 ±30px 松手（**按住不松不吸附**，从两边拖回屏内也不吸附）
   → **100ms 滑到 mini 位** + mini-enter 3.2s。
3. **吸附态点击**：**350ms 抛物线跳出**（弧峰 40px）回到进 mini 前的位置（落点钳制在屏内并避开吸附区 100px）。吸附态**只响应左键**，
   拖不动、无右键。

- **贴边方向**：贴右侧用素材原样（招手是左手，朝屏内）；**贴左侧整体镜像**（招手变右手、朝屏内，身体与动画方向一起翻转）。
- **眼睛方向**：静止贴边时**朝屏内张望**（贴左看右、贴右看左）；**平移过程中看移动方向**（往左滑看左、往右滑看右）；
  探头或展开后恢复跟随鼠标；睡着 / 免打扰时保持 mini-sleep。贴边落位（enter 动画）期间就已经朝屏内，不等动画结束才转。
- **mini 状态槽**：mini-idle（常态，SVG 自带呼吸 / 眨眼 / 摆臂）、mini-enter / mini-enter-sleep（入场，DND 用 enter-sleep）、
  mini-working、mini-alert / mini-happy / mini-sleep、mini-peek（悬停探头）。同一尺寸裁切（`offsetRatio 0.486`，不缩放、不画气泡）。
- **探头**：鼠标移到吸附位置 → 探出来一大部分并招手 + 眨眼，没点击就缩回；**招手的手永远朝屏幕中心那一侧**（贴右侧用素材原样、招手的是左手；贴左侧整体镜像、招手的是右手）；**睡着（收盘 / DND）时保持 mini-sleep，不招手、不探头**。

### 事件与本地 HTTP 钩子

行情刷新、涨跌越阈值、趋势信号翻转、市场状态切换时发内部事件，桌宠订阅它们：

```json
{ "type": "quote.threshold", "message": "⚠️ 贵州茅台 -5.50%", "symbol": "sh600519", "ts": 1766620800.0,
  "level": "error", "data": { "icon": "🚨", "name": "贵州茅台", "price": "1410.00", "pct": "-5.50%" } }
```

`type`：`quote.refresh.start` / `quote.refresh.ok` / `quote.error` / `quote.threshold` / `signal.flip` / `market.state` / `user.edit`。
`level`（可选）：`info` / `warn` / `error` / `success`；`data`（可选）：气泡模板字段。阈值和信号做了去抖：同一级别只发一次。

**本地 HTTP 事件入口（可选，默认关）**：`settings.json` 的 `pet.hook_port` > 0 时，Electron 在 `127.0.0.1:<hook_port>`
起极简 HTTP 端点，`POST /state` 一条上面那种事件 JSON 驱动桌宠（body 上限 64KB，解析失败 400）。无 UI、**无鉴权**——
只靠 `127.0.0.1` 兜底，同机任何进程都能发事件；不需要就留空（默认 0）。

钩子事件和内部行情事件**走同一条状态机路径**：切换对应状态动画（thinking / working / editing / approval / success /
error / sleeping）、更新气泡并按规则自动弹（approval / error / success / 阈值 / 信号）；同样受优先级、最短显示时长约束，
DND 与会议模式期间屏蔽，睡着时非 DND 事件会唤醒。没有 `data` 字段时气泡退回 `message` 文本。

![HTTP 钩子驱动](docs/pet/hook-states.gif)
*`curl POST /state` 驱动：threshold warn → approval + 气泡，threshold error → error + 气泡，market.state CLOSED → sleeping + 气泡*

```bash
curl -X POST 127.0.0.1:23333/state -d '{"type":"quote.threshold","message":"⚠️ 茅台跌破 1500","symbol":"sh600519","level":"warn"}'
```

### 主题与扩展（换主题 / 装扮）

主题是**数据驱动**的 —— 状态→素材映射、mini 槽、眼睛坐标 / 镜像、命中框、气泡配色、优先级、最短显示时长、装扮层都在
`pet-electron/theme/theme.json`，素材在 `pet-electron/assets/<主题>/`（`*.svg` + `mini/*.svg` + `accessories/`）。
**换主题 = 换素材目录 + 换 theme.json，不用改代码**：

- **内置主题**：`pet-electron/theme/theme.json` + `pet-electron/assets/clawd/`（打包版在 `resources/theme/` 与 `resources/assets/clawd/`）。
- **外部主题**：建一个目录（含 `theme.json` 和 `assets/<name>/`），在 `%LOCALAPPDATA%\Splitflap-quote\settings.json` 的
  `pet.theme_dir` 写该目录，重启桌宠生效（`pet.theme_id` 记当前主题 id）。
- **状态→动画映射表**（换主题只换素材与映射，不改状态机逻辑）：
  - `states.<状态>.file`（idle / thinking / working / editing / approval / error / success / sleeping / drowsy / dizzy / drag /
    yawn / collapse / wake）+ `minDisplaySec`
  - `priority`（error 7 > approval 6 > success 5 > working 4 > editing 3 > thinking 2 > idle 1 > sleeping 0）
  - `mini.states`（idle / enter / enter_sleep / crabwalk / peek / working / alert / happy / sleeping）+ `mini.offsetRatio`
  - `idleAnimations`（`file` / `sec` / `mirrorOnRight`）；`reactions`（`click_left` / `click_right` / `annoyed` / `double`：`files` + `sec`）；
    `workingTiers`（`min` + `file`）
  - `eye`（`ratioX` / `ratioY` / `maxOffset` / `bodyScale` / `shadowShift` / `followStates`）
  - `hitBoxes`（`default` / `sleeping` / `wide` / `perFile` / `wideFiles` / `sleepingFiles`，SVG 用户坐标）
  - `bubble`（`bg` / `fg` / `stroke` / `radius` / `padding` / `fontSize` / `lineHeight` / `width` / `maxLines` / `pin`）
- **装扮 / 配件层（预留扩展点，第一版为空）**：`theme.json` 的 `accessories` 数组；渲染层已有 `#accessories` 挂载点。
  每项：`{ "id": "cowboy-hat", "file": "accessories/hat.svg", "slot": "head", "x": 0, "y": 0, "scale": 1, "z": 5,
  "when": { "always": true } | { "states": ["idle","success"] } | { "random": { "chance": 0.1 } } }`。
  `file` 指向 `assets/<主题>/accessories/` 下的 SVG；`slot` 目前 `body` / `head`（`head` 缩放原点在底部）。
- 仓库自带的 Clawd 素材是原始 SVG（未修改）：呼吸、眨眼、摆臂和各状态小剧场来自 SVG 内嵌 `<style>`，桌宠只负责换帧、
  平移 `#eyes-js` / `#body-js` / `#shadow-js` 和量命中矩形。详见 `pet-electron/assets/clawd/ASSETS-NOTICE.md`。

---

## 已知限制

- **只支持 Windows**。用了 Win32 API（去标题栏、色键抠图）、tkinter、Windows 系统字体路径。
- **exe 未签名** → 首次运行 SmartScreen 会拦截，点「仍要运行」即可。
- **美股 5 日分时粒度较粗**：只有 5 分钟 K（每天 78 个点），因为新浪只提供这个粒度。
- **美股没有盘前 / 盘后的真实分时数据**，只有常规交易时段。
- **字体路径硬编码**在源码里（微软雅黑、Segoe UI、Consolas）。换系统或精简版 Windows 可能缺字体，会回退到默认字体。
- **自选列表**存在 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（固定用户目录，更新/挪动 exe、关机清理下载目录都不会丢；旧版放在 exe 同目录或 `StockQuoteWidget` 下的会自动迁移），最多 20 只；改文件后用右键菜单「重新加载自选」。
- **趋势信号**仅为基于价格变化与 ALMA 平滑的指标演示，不构成任何投资建议。
- **多市场状态**按工作日 + 自动休市表判断（A股 / 港股按年抓取并缓存，美股按 NYSE 规则本地计算，已处理美股夏令时）；支持整日休市，**不支持半日市 / 临时休市 / 交易所临时公告**。
- **桌宠（可选模块）**：仅主屏（判边 / 钳制 / 贴边 / 位置记忆按主屏 workArea）；换主题 / 外部主题需重启桌宠生效；气泡宽度 / 行数由 CSS 控制（`theme.json` 的 `bubble.width` / `maxLines` 暂未接线）；本地 HTTP 钩子无鉴权；打包版只对桌宠做过启动 / 退出冒烟（窗口出现、0 残留、设置恢复），开发模式 e2e 32 项覆盖状态机与交互。

---

## Star History

<p align="center">
  <a href="https://www.star-history.com/#Tuus-Ai/Splitflap-quote&Date">
    <img src="https://api.star-history.com/svg?repos=Tuus-Ai/Splitflap-quote&type=Date" width="880" alt="Star History Chart">
  </a>
</p>

---

## 开发说明

单文件 `splitflap_quote.py`，约 3700 行，无框架；另有一个可选的 `pet/` 包（桌宠，默认不启用）+ 一个 Electron 渲染子应用 `pet-electron/`（桌宠启用时由主程序 spawn）。

**渲染**：整张卡片用 Pillow 画成一张 RGBA 图，再贴到 tkinter Canvas（tkinter 画不出圆角、翻牌格、渐变）。先按 2× 超采样绘制，再用 BOX 滤镜缩到物理像素 —— 不用 LANCZOS，因为它缩小 2× 时会在高对比边缘产生振铃。

**圆角透明**：Tk 的 PhotoImage 不支持 per-pixel alpha（8.6 实测会丢掉 alpha 通道），所以用 `-transparentcolor` 色键抠图。色键只抠**完全等于**色键色的像素，所以边缘必须只有「卡片色」和「纯色键色」两种，中间态会抠不干净。

**DPI**：canvas 坐标单位是物理像素，PhotoImage 也必须是物理尺寸，所以渲染时按屏幕缩放系数（`winfo_fpixels("1i")/96`）输出。

**点击外部最小化**用 `GetAsyncKeyState` 的**低位（latched）**做按下检测 + 光标是否在窗口矩形外，60ms 轮询。只看高位会漏掉短于轮询间隔的点击。

---

## 致谢

- Clawd 像素画参考自 [clawd-tank](https://github.com/marciogranzotto/clawd-tank) by [@marciogranzotto](https://github.com/marciogranzotto)
- Clawd 角色设计归属 [Anthropic](https://www.anthropic.com)。本项目是非官方粉丝项目，与 Anthropic 无官方关联；桌宠素材不在 MIT 许可范围内，详见 `pet-electron/assets/clawd/ASSETS-NOTICE.md`
- 行情数据来自新浪 / 腾讯等公开接口，仅供展示

---

## 许可证

[MIT](LICENSE) © 2026 Tuus-Ai

桌宠模块的**代码**（`pet/`、`pet-electron/`、`tools/`、主程序里的桌宠钩子）同为 MIT：状态机、窗口、交互、渲染均为独立实现，状态机与动画规则按公开行为与通用设计自行实现。

仓库自带的 **Clawd SVG 素材及其内嵌的动画样式**，角色版权归 Anthropic / 原作者：它们**不在 MIT 范围内**，本项目是非官方粉丝项目，与 Anthropic 无关联、未获其背书。仓库里只放 Clawd，不打包其他角色素材；`tools/strip_svg.py` 剥掉内嵌样式的版本输出到 `pet-electron/assets/clawd-static/`，不覆盖运行时素材。详见 `pet-electron/assets/clawd/ASSETS-NOTICE.md`。

---

<p align="center">
  Author: <a href="https://github.com/Tuus-Ai">Tuus-Ai</a> · More projects: <a href="https://github.com/Tuus-Ai">github.com/Tuus-Ai</a>
</p>

---

<p align="center">
  更多好物分享，小红书：Tuus
</p>
