<p align="center">
  <img src="assets/hero.png" width="880" alt="Splitflap-quote：把行情钉在桌面角落，价格像机场登机牌一样翻">
</p>

<h1 align="center">Splitflap-quote</h1>

<p align="center">
  <em>把行情钉在 Windows 桌面角落的小窗。</em>
</p>

<p align="center">
  <img src="https://img.shields.io/github/stars/Tuus-Ai/Splitflap-quote?style=flat-square&color=111111&label=stars" alt="Stars">
  <img src="https://img.shields.io/github/v/release/Tuus-Ai/Splitflap-quote?style=flat-square&color=111111&label=release" alt="Release">
  <img src="https://img.shields.io/badge/platform-Windows-111111?style=flat-square" alt="Windows">
  <img src="https://img.shields.io/badge/python-3.13-111111?style=flat-square" alt="Python 3.13">
  <img src="https://img.shields.io/badge/license-MIT-111111?style=flat-square" alt="MIT license">
</p>

<p align="center">
  <a href="https://www.xiaohongshu.com/search_result?keyword=Tuus" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/%E5%B0%8F%E7%BA%A2%E4%B9%A6-Tuus-FF2442?style=flat-square" alt="小红书 Tuus">
  </a>
</p>

> **本工具只展示行情，不提供任何投资建议。** 数据来自公开接口，可能有延迟，请以交易所和券商的正式数据为准。

> **v1.27 更新** —— 主卡片涨跌幅下方、迷你胶囊、托盘悬浮都显示**涨跌额（点数）**；自选列表每行显示**实时价格 / 涨跌额（点数）/ 涨跌幅%**（15s 刷新）；修复首次双击打开时白框闪一下；自选配置固定存 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（旧位置自动迁移），关机 / 更新 exe 都不丢。
>
> **v1.26 修复：自选列表不再丢** —— 配置改存 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（跟 exe 放哪无关），旧位置自动迁移；关机、换新版 exe、挪目录都不丢自选。
>
> **v1.25 亮点：趋势叠加（趋势信号）** —— 日K / 周K / 月K 上叠加自适应滤波趋势线（低饱和青/灰虚线）与翻转时的 **BUY / SELL** 标签，右键菜单里可开关（后新增「趋势丝带」）；分时 / 5日不显示，信号按收盘确认。详见 [趋势叠加（趋势信号）](#趋势叠加趋势信号)。

---

## 快速开始

[**前往 Releases 下载最新版**](https://github.com/Tuus-Ai/Splitflap-quote/releases/latest) → 下载附件 `Splitflap-quoteV1.27.exe`（约 31 MB），双击运行。不需要装 Python。

系统要求：**Windows 10 / 11**（64 位）。

> **首次运行会弹 SmartScreen「未知发布者」** —— exe 未做代码签名（个人项目），点 **更多信息 → 仍要运行** 即可。

---

## 登机牌式翻牌价格

<p align="center">
  <img src="assets/hero.png" width="880" alt="价格不是普通数字，是一格一格翻的翻页牌：每个数字占一格，中间一道横缝，像机场的登机牌">
</p>

价格不是普通数字，是一格一格翻的翻页牌（split-flap）—— 每个数字占一格，中间一道横缝，像机场的登机牌。

红涨绿跌。小数位用弱一档的同色系区分，一眼看出价格精度到哪一位。

价格单位自动标注：指数 `POINT`、A股 `CNY`、港股 `HKD`、美股 `USD`。

---

## 完整卡片

<p align="center">
  <img src="assets/card-dark.png" width="420" alt="展开态完整卡片：顶栏搜索、名称代码、翻牌价格、涨跌幅、昨收今开最高最低、周期切换、分时图、自选列表">
</p>

一个窗口看完一只标的：名称、代码、状态（`LIVE` / `BREAK` / `CLOSED` / `PRE` / `AH`）、翻牌价格、涨跌幅 + 涨跌额、昨收 / 今开 / 最高 / 最低、周期切换、走势图、自选列表。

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

v1.25 新增的重点功能：在日K / 周K / 月K 图上叠加一条自适应滤波趋势线，并在趋势翻转的位置标出 **BUY / SELL**。参考 TradingView 脚本 Trend SS (TSS) 的核心逻辑做精简实现，**只在本地计算、不发网络请求**。

**入口**：右键菜单 → **趋势叠加**，四个开关，**默认只开「显示趋势信号」**（趋势丝带 / 染色 / ALMA 默认关）；只在日K / 周K / 月K 生效（分时 / 5日不显示，避免闪烁）。

- **显示趋势信号**（默认开）—— 自适应滤波趋势线（filter，**低饱和青 / 灰虚线**，跟 MA5/20/60 的实线区分）+ 翻转时的 **BUY / SELL** 小标签（BUY 绿、在 K 线下方；SELL 红、在上方）。标签按趋势幅度自动留 6~8px 间距，贴顶时 SELL 挪到前一根 K 线正上方。
- **趋势丝带**（默认关）—— 14 条不同周期的 ALMA（8 ~ 56）取上下包络，做成**分时图那样的「上沿线 + 向下渐变面积」**：上涨段**紫蓝** / 下跌段**绿**，画在蜡烛后面；**开启时会自动隐藏 MA 5/20/60（线和图例）**，避免叠在一起。浅色主题下渐变透明度略高、上/下沿线粗细与深色模式一致。
- **信号蜡烛染色**（默认关）—— 开启后按趋势轻染 K 线实体（影线不变）：**牛红 / 熊绿 / 中性灰**（趋势还没走出方向的 bar 是灰的）。
- **显示 ALMA 均线**（默认关）—— ALMA Medium (32/0.8/5) / Long (128/0.8/5)，低透明度**虚线**，不跟 MA5/20/60 抢。

**日K 默认灵敏度调低**：日K 用 `TREND_LEN=12 / MULT=2.0`（周K / 月K 仍是 `8 / 1.5`），翻转次数明显减少；同时如果两个 BUY / SELL 标签水平距离太近，后一个会自动跳过，不会糊成一串小贴纸。BUY / SELL 标签两套主题统一成「同色系底 + 同色字」：浅色主题**浅底深字**、深色主题**深底亮字**，两边对比度一致。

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

- **深色主题**：卡片底深松绿灰，翻牌格**深松绿灰 + 上/下沿极细暖金线**（数字颜色不动），卡片**细暖金边** + 顶部暖金细线 + 右上角一颗很小的金色**圣诞树线稿**；当前周期 / 自选高亮换成低饱和暖金底色；`LIVE` 保持红点，外圈加一点暖金光晕（BREAK / CLOSED 仍灰）。
- **浅色主题**：卡片底**奶油白**，翻牌格**暖米白 + 浅金描边**，边框 / 顶部细线 / 右上角圣诞树是**松绿**；选中态用低饱和松绿；自选行红绿数字加深约 7%，BUY/SELL 标签文字也再深一档。
- 卡片四角各有一颗极淡的静态雪点；迷你登机牌是展开卡片顶部裁切，自动带上边线、翻牌金线和圣诞树；托盘图标在头像右上角叠一颗极小圣诞树（不改主体形状）。
- **雪花飘落**：皮肤子菜单里单独一个开关，**默认关**；开启后 16 片雪花**只落在左右边缘**（不进价格 / 图表中心），分两级：4 颗稍亮小星点 + 12 颗极淡小点，极慢漂移；最小化到托盘或切回默认皮肤会自动停。
- 皮肤 / 雪花选择记在 `%LOCALAPPDATA%\Splitflap-quote\settings.json`，下次启动保持；切回「默认」一键还原并自动关雪花。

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
# 产物：dist\Splitflap-quoteV1.27.exe
```

> 打包前先关掉正在运行的小窗 —— exe 被占用时 PyInstaller 会写到一半失败。

### 重新生成 README 素材

```bash
python tools/make_readme_assets.py
```

---

## 已知限制

- **只支持 Windows**。用了 Win32 API（去标题栏、色键抠图）、tkinter、Windows 系统字体路径。
- **exe 未签名** → 首次运行 SmartScreen 会拦截，点「仍要运行」即可。
- **美股 5 日分时粒度较粗**：只有 5 分钟 K（每天 78 个点），因为新浪只提供这个粒度。
- **美股没有盘前 / 盘后的真实分时数据**，只有常规交易时段。
- **字体路径硬编码**在源码里（微软雅黑、Segoe UI、Consolas）。换系统或精简版 Windows 可能缺字体，会回退到默认字体。
- **自选列表**存在 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（固定用户目录，更新/挪动 exe、关机清理下载目录都不会丢；旧版放在 exe 同目录或 `StockQuoteWidget` 下的会自动迁移），最多 20 只；改文件后用右键菜单「重新加载自选」。
- **趋势信号**仅为基于价格变化与 ALMA 平滑的指标演示，不构成任何投资建议。

---

## Star History

<p align="center">
  <a href="https://www.star-history.com/#Tuus-Ai/Splitflap-quote&Date">
    <img src="https://api.star-history.com/svg?repos=Tuus-Ai/Splitflap-quote&type=Date" width="880" alt="Star History Chart">
  </a>
</p>

---

## 开发说明

单文件 `splitflap_quote.py`，约 2200 行，无框架。

**渲染**：整张卡片用 Pillow 画成一张 RGBA 图，再贴到 tkinter Canvas（tkinter 画不出圆角、翻牌格、渐变）。先按 2× 超采样绘制，再用 BOX 滤镜缩到物理像素 —— 不用 LANCZOS，因为它缩小 2× 时会在高对比边缘产生振铃。

**圆角透明**：Tk 的 PhotoImage 不支持 per-pixel alpha（8.6 实测会丢掉 alpha 通道），所以用 `-transparentcolor` 色键抠图。色键只抠**完全等于**色键色的像素，所以边缘必须只有「卡片色」和「纯色键色」两种，中间态会抠不干净。

**DPI**：canvas 坐标单位是物理像素，PhotoImage 也必须是物理尺寸，所以渲染时按屏幕缩放系数（`winfo_fpixels("1i")/96`）输出。

**点击外部最小化**用 `GetAsyncKeyState` 的**低位（latched）**做按下检测 + 光标是否在窗口矩形外，60ms 轮询。只看高位会漏掉短于轮询间隔的点击。

---

## 许可证

[MIT](LICENSE) © 2026 Tuus-Ai

---

<p align="center">
  更多好物分享，小红书：Tuus
</p>
