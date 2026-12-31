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

> **v2.0 要点**
>
> - **圣诞限定皮肤**（右键 → 皮肤 → 圣诞限定）：松绿 + 暖金 + 奶油白，**不改红涨绿跌**；小圣诞树、3D 圣诞帽、`LIVE` 小鹿头；雪花飘落默认关。详见 [圣诞限定皮肤（可选）](#圣诞限定皮肤可选)。
> - **趋势叠加**（右键 → 趋势叠加）：`显示趋势信号`（BUY / SELL，按周期自动切档）、`趋势丝带`（默认关，开时用 ALMA 替代 MA）。详见 [趋势叠加（趋势信号）](#趋势叠加趋势信号)。
> - **自选每行显示实时价格 / 涨跌额 / 涨跌幅%**；分时图 VWAP 均价线；自选配置固定存 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（关机 / 更新不丢）；价格小数位按品种统一（ETF 3 位 / 指数 2 位 / A 股 2 位 / 港股 3 位）。

---

## 快速开始

[**前往 Releases 下载最新版**](https://github.com/Tuus-Ai/Splitflap-quote/releases/latest) → 下载两个附件放在**同一目录**：

- `Splitflap-quoteV2.0.exe`（约 31 MB）—— 主程序，双击运行
- `Splitflap-quote-pet-electron-v2.1.0-pet.zip` → 解压得到 `pet-electron/` 文件夹（**桌宠需要它**，否则桌宠起不来）

不需要装 Python。**桌宠默认关闭**：打开后右键卡片 →「桌宠」→ 勾选「桌宠模块」。

系统要求：**Windows 10 / 11**（64 位）。

> **首次运行会弹 SmartScreen「未知发布者」** —— exe 未做代码签名（个人项目），点 **更多信息 → 仍要运行** 即可。

> **桌宠没出现？** 多半是缺 `pet-electron` 文件夹、没勾「桌宠模块」，或「显示桌宠」被点掉了（它是开关，默认勾着）。右键 →「桌宠」里会自动出现 **「⚠ 桌宠没启动…」/「⚠ 桌宠被藏起来了…」** 诊断项，点它看原因并可一键恢复显示、归位。

<details>
<summary><b>桌宠不显示 / 起不来 —— 排查步骤</b></summary>

1. **看诊断**：右键主卡片 →「桌宠」→「⚠ 桌宠没启动… / ⚠ 桌宠被藏起来了… / ⚠ 桌宠没启动，点这里看原因」，会列出原因（缺目录 / 显示没勾 / 会议中 / 位置在屏外 / 素材缺失），并可一键恢复显示并归位。
2. **看日志**：`%LOCALAPPDATA%\Splitflap-quote\pet.log`（每次启动桌宠时重写）。开头就是自检：窗口位置/尺寸/是否可见/是否透明兜底、屏幕 workArea 与 DPI 缩放、显示器数量、IPC 端口和是否连上、素材目录存在与否。任何异常都会写进这个文件，不会静默。
3. **删位置记忆**：删掉 `%LOCALAPPDATA%\Splitflap-quote\settings.json` 里 `pet.pet_pos` 那行（或整段 `pet`）——分辨率/多屏变了导致的坐标失效会被自动重置为居中，也可以手动删；旧的坏格式有时会被忽略。
4. **`--debug` 启动**：`Splitflap-quoteV2.0.exe --debug`（源码：`python splitflap_quote.py --debug`）会同时打开桌宠的 `--trace`，把渲染层日志写到 `%TEMP%\pet_electron.log`。
5. **安全模式（不透明窗口）**：如果机器/显卡驱动不支持逐像素透明窗口，右键 →「桌宠」→「安全模式（不透明窗口）」（或 `settings.json` 里 `pet.safe_window: true`，或环境变量 `PET_SAFE_WINDOW=1`），桌宠会以不透明深色小窗显示。
6. **自动降级 / 兼容档位**：渲染进程崩溃会自动 reload → 关渲染沙箱重建 → 切不透明窗口并提示；仍不行会写 `%LOCALAPPDATA%\Splitflap-quote\pet.ladder` 升级兼容档位（加 `--no-sandbox`、换 GPU 参数、`--disable-gpu-sandbox` 等，逐级重试），全过程写 `pet.log`，不会只剩进程看不到画面。删 `pet.ladder`（或点诊断里的恢复）可回到正常档位重试。
7. **杀毒 / 权限**：把 `pet-electron` 目录加入杀毒白名单（个别安全软件会拦截子进程/透明窗口）；退出桌宠后删掉 `%LOCALAPPDATA%\Splitflap-quote\pet.port`（残留端口文件），再把 `pet-electron.zip` 重新解压到 exe 同目录。
8. **多屏 / 缩放**：桌宠只认主屏 workArea；屏幕缩放 125% / 150% 都支持，坐标都是 DIP。位置越界会被收进主屏并重置。

</details>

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

**入口**：右键菜单 → **趋势叠加**，三个开关；默认只开「显示趋势信号」，趋势丝带默认关；只在日K / 周K / 月K 生效。

| 开关 | 效果 |
|---|---|
| 显示趋势信号（默认开） | 自适应滤波趋势线（灰虚线）+ 翻转处 **BUY / SELL** 标签（绿 / 红），标签自动避让、贴顶时上移 |
| 趋势丝带（默认关） | 14 条 ALMA 取上下包络的渐变面积（上涨紫蓝 / 下跌绿），画在蜡烛后面；开启时自动隐藏 MA，改用 ALMA |
| ALMA 均线（默认勾选） | 丝带开启时代替 MA：ALMA Medium (32/0.8/5)，周K / 月K 数据足够再叠 ALMA Long (128) |

**按周期自动切默认档**：日K 12 / 2.0（降敏）、周K 16 / 2.5（过滤小波动）、月K 12 / 1.8（早期可用），
`compute_trend()` 按当前周期自动读取 `TREND_PARAMS`。

**原理**：先算价格波动幅度的 ALMA 平滑得到「自适应幅度」，收盘价偏离超过它时趋势线才移动 —— 小波动被过滤、大波动才确认方向；
由降转升标 BUY、由升转降标 SELL；最后一根未收盘 K 线不画信号，避免盘中闪烁。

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

右键菜单 → **皮肤** → **圣诞限定**。只换配色 token 和几个装饰点，**红涨绿跌、趋势信号、BUY/SELL、自选三列都不变**：

- **配色**：深色主题深松绿灰 + 暖金描边，浅色主题奶油白 + 浅金；翻牌格、选中项、自选当前行、图表均价线统一换成松绿 / 暖金系。
- **装饰**：右上角小圣诞树、名称旁小雪花、展开态左右边缘半圆票根缺口、自选区上方撕线、倾斜的 3D 圣诞帽（画在圆角遮罩之后）。
- **状态点**：`LIVE` 换成小鹿头 + 鹿角，`BREAK` 变暖金小灯点，`CLOSED / PRE / AH` 保持灰。
- **雪花飘落**：子菜单单独开关，**默认关**；开启后只落在左右边缘带，极慢漂移；最小化到托盘或切回默认皮肤自动停。

皮肤 / 雪花记在 `%LOCALAPPDATA%\Splitflap-quote\settings.json`，切回「默认」一键还原。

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

桌宠子应用单独打包（`cd pet-electron && npm install && npx electron-builder --win dir`，Electron 下载走
`ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/`），产物 ~280 MB（只保留 `zh-CN` / `en-US` 两个 locale，
并删掉桌宠用不到的 `ffmpeg.dll` / `dxcompiler.dll` / 崩溃上报 / Chrome UI pak，详见 `pet-electron/after-pack.js`）。

> **分发**：`dist\Splitflap-quoteV2.0.exe` 和 `dist\pet-electron\` 必须放在同一目录（子目录名固定为 `pet-electron`，
> 主程序按这个路径 spawn `SplitflapPet.exe`）。首次运行无需联网，Electron 自带 Chromium。

### 重新生成 README 素材

```bash
python tools/make_readme_assets.py
```

---

## 桌宠（可选）

一只 Clawd 趴在桌面角落跟着行情换状态。**默认关闭**，关着时程序行为和原来完全一样。

![桌宠与主卡片](docs/pet/scenes/card-pet-idle.jpg)

*桌宠就贴在主卡片旁边（真实桌面壁纸上的实机效果）*

### 状态机

行情事件 → 状态 → 动画。优先级 `error > approval > success > working > editing > thinking > idle > sleeping`，
每个状态有最短显示时长（error 5s / approval 4s / success 3s / working·editing·thinking 1s / idle·sleeping 0.5s）。

| 状态 | 触发 | |
|---|---|---|
| **idle** | 行情平稳 | <img src="docs/pet/states/idle.gif" width="520" alt="idle 待机"> |
| **thinking** | 开始拉行情 | <img src="docs/pet/states/thinking.gif" width="520" alt="thinking 拉取行情"> |
| **working** | 10 秒内连续换股 | <img src="docs/pet/states/working.gif" width="520" alt="working 连续换股"> |
| **editing** | 开盘 / 手动编辑 | <img src="docs/pet/states/editing.gif" width="520" alt="editing 编辑"> |
| **approval** | 跌超 2% / 趋势翻转 | <img src="docs/pet/states/approval.gif" width="520" alt="approval 跌超 2%"> |
| **success** | 涨超 3% | <img src="docs/pet/states/success.gif" width="520" alt="success 涨超 3%"> |
| **error** | 跌超 5% / 行情失败 | <img src="docs/pet/states/error.gif" width="520" alt="error 跌超 5%"> |
| **sleeping** | 空闲睡眠 / 收盘 / 免打扰 | <img src="docs/pet/states/sleeping.gif" width="520" alt="sleeping 睡眠序列"> |

### 交互

| | |
|---|---|
| <img src="docs/pet/states/bubble.gif" width="420" alt="气泡"><br>**气泡**：单击显示，📌 钉住，重要提醒自动弹 6 秒 | <img src="docs/pet/states/drag.gif" width="420" alt="拖拽"><br>**拖拽**：挤眼晃腿，绝对锁光标，松手才钳制到主屏 |
| <img src="docs/pet/states/dizzy.gif" width="420" alt="眩晕"><br>**眩晕**：3 秒内转够 5 圈 → 5.5 秒金星 | <img src="docs/pet/eye-follow.gif" width="420" alt="眼睛跟随"><br>**眼睛跟随**：瞳孔随光标转，身体和阴影跟着挪 |

**HTTP 钩子**：`POST /state` 驱动同一套状态机与气泡：

<img src="docs/pet/states/hook.gif" width="480" alt="HTTP 钩子">

### 极简（贴边）

| | |
|---|---|
| <img src="docs/pet/states/mini-snap.gif" width="420" alt="极简吸附"> | <img src="docs/pet/states/mini-wave.gif" width="420" alt="极简探头"> |

蟹步走向最近边 → 抛物线跳出 → mini-enter → 贴边；悬停探头招手（**招手的手永远朝屏幕中心那侧**），
移开缩回。贴左整体镜像、眼睛静止朝屏内、平移看移动方向。

### 其它

- **免打扰 / 会议**：DND 直接睡并屏蔽事件；会议模式隐藏 30 分 / 1 / 2 小时，可提前结束并立刻恢复交互。
- **位置记忆**：`pet.pet_pos`，重启恢复并收进主屏 workArea。
- **开关**：主卡片右键「桌宠」级联（模块 / 显示 / 极简 / 休眠 / 会议 / 气泡 / 自动提醒）。

![桌宠菜单](docs/pet/context-menu.png)

*主卡片右键「桌宠」级联菜单（真实桌面壁纸上）*

### 实现与扩展

桌宠是独立的 Electron 子应用（`pet-electron/`）：Python 主程序只做事件源和菜单设置下发，状态机 / 双窗口 / 拖拽 /
极简 / 眼睛 / 气泡 / 睡眠 / DND / 眩晕 / 位置记忆 / 会议 / HTTP 钩子都在 Electron 内（DIP 统一，无跨进程坐标对账）。

- **主题数据驱动**：状态→素材、mini 槽、眼睛参数、命中框、气泡配色、优先级、最短显示时长、装扮层都在
  `pet-electron/theme/theme.json`，素材在 `pet-electron/assets/<主题>/`。**换主题 = 换目录 + 配置，不改代码**；
  外部主题用 `pet.theme_dir` 指定（重启生效）；`accessories` 装扮层已预留（第一版为空）。
- **本地 HTTP 钩子**：`pet.hook_port` > 0 时起 `127.0.0.1:<hook_port>/state`，`POST` 一条事件 JSON 即可驱动（走同一状态机，
  受优先级 / 最短显示时长 / DND / 会议约束；**无鉴权**，只靠 127.0.0.1）。默认关闭。

细节与字段说明见 [docs/guides/features.zh-CN.md](docs/guides/features.zh-CN.md)。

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
- **桌宠（可选模块）**：仅主屏（判边 / 钳制 / 贴边 / 位置记忆按主屏 workArea）；换主题 / 外部主题需重启桌宠生效；气泡宽度 / 行数由 CSS 控制（`theme.json` 的 `bubble.width` / `maxLines` 暂未接线）；本地 HTTP 钩子无鉴权；打包版只对桌宠做过启动 / 退出冒烟（窗口出现、0 残留、设置恢复），开发模式 e2e 42 项覆盖状态机与交互。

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
- README 桌宠配图的桌面壁纸来自作者自己的古画素材（`docs/pet/bg-cranes.jpg`）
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
