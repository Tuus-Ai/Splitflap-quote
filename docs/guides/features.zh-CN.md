# 完整功能说明

[← 返回 README](../../README.zh-CN.md) · [English](features.md)

Splitflap-quote 是一个只展示行情的 Windows 桌面小窗：把一只股票或指数钉在桌面角落，价格像机场登机牌一样一格一格翻。**只读行情，不荐股、不预测、不承诺收益。** 可选附送一只 Clawd 桌宠（默认关闭）。

---

## 1. 窗口形态

- **完整卡片**：顶栏搜索框、名称与代码、市场状态胶囊（`LIVE` / `BREAK` / `CLOSED` / `PRE` / `AH` + 交易时段 + 距开盘 / 收盘倒计时）、翻牌价格、涨跌幅 + 涨跌额、昨收 / 今开 / 最高 / 最低、周期切换、走势图、3 行自选列表、页脚（成交额 / 换手 / 量比）。
- **迷你登机牌**：把卡片拖到**屏幕上边**松手 → 收成同一套渲染的顶部裁切（宽度不变、高度收起），可沿顶边横向拖动，单击展开。左右边不吸附。
- **系统托盘**：拖到屏幕下边或点击窗口外 → 最小化到托盘，只留图标，悬浮显示名称 + 价格 + 涨跌额 + 涨跌幅；左键恢复，右键菜单（恢复 / 退出）。
- **单实例**：重复启动会把已有窗口唤回前台；支持 `--symbol`、`--watchlist` 参数。

## 2. 价格显示

- 登机牌式翻牌数字，红涨绿跌，小数位用弱一档同色系区分。
- 统一小数位规则：**ETF 3 位、指数 2 位、A 股 2 位、港股 3 位**（优先用接口返回的原始小数位），主价格、昨收 / 今开 / 最高 / 最低、均价、十字线气泡、自选列表全部一致；涨跌幅固定 2 位。
- 单位自动标注：指数 `POINT`、A 股 `CNY`、港股 `HKD`、美股 `USD`。

## 3. 行情与图表

- **数据源**：新浪 / 腾讯公开行情接口（实时报价、分时、K 线），15 秒刷新。
- **五种周期**：分时 / 5 日 / 日 K / 周 K / 月 K；滚轮缩放 K 线根数（20 ~ 300 根）；记住上次所选周期。
- **均线**：日 K 及以上叠加 MA 5 / 20 / 60（蓝 / 橘黄 / 紫），左上角图例。
- **分时**：VWAP 均价线 + 右上角均价标注；底部常驻最高 / 最低。
- **十字线**：鼠标划过图表出十字线 + 时间 / 价格气泡。
- **趋势叠加**（右键 → 趋势叠加，三个开关，本地计算不发请求）：
  - `显示趋势信号`（默认开）：自适应滤波趋势线（虚线）+ 翻转处 BUY / SELL 标签；按周期自动选档（日 K 12/2.0 · 周 K 16/2.5 · 月 K 12/1.8）；标签防挤、避开图例。
  - `趋势丝带`（默认关）：14 条 ALMA 上下包络的渐变面积，上涨紫蓝 / 下跌绿；开启时自动隐藏 MA，改用 ALMA。
  - `ALMA 均线`（丝带开启时替代 MA）：ALMA Medium 32，周 / 月 K 数据足够时叠 ALMA Long 128。
  - 信号按收盘确认，最后一根未收盘 K 线不画信号。**仅为指标演示，不构成投资建议。**

## 4. 搜索与自选

- **搜索换股**：双击顶栏搜索框输入；名称和代码都认（`平安` / `601933` / `sz000001`）；边敲边出候选，↑ / ↓ 选、回车切换、Esc 收起。
- **自选**：底部 3 行，最多 20 只；每行名称 + 代码 + 现价 + 涨跌额 + 涨跌幅（实时刷新）；滚轮或 ↑ / ↓ 翻页；单击切换；右键增删当前标的。
- 配置文件固定存 `%LOCALAPPDATA%\Splitflap-quote\watchlist.json`（旧位置自动迁移）；右键「编辑 watchlist.json」用系统编辑器打开，「重新加载自选」免重启。
- 非 `LIVE` 的自选标的自动淡化；已满 20 只、已在自选中都有提示。

## 5. 多市场

| 市场 | 代码格式 | 例子 |
|---|---|---|
| 上交所 | `sh` + 6 位 | `sh600519` |
| 深交所 | `sz` + 6 位 | `sz000001` |
| 港股 | `hk` + 5 位 | `hk01810` |
| 美股 | `us` + 代码 | `usAAPL.OQ` / `usIXIC` |

- 个股 / ETF / 指数都支持；不确定代码时搜名称即可。
- **交易时段**：A 股（未开盘 / 盘前 / 早盘 / 午休 / 午盘 / 已收盘 / 休市）、港股（多盘后）、美股（按美东时间 + 夏令时）；状态与倒计时每 15 秒校准，跨时段自动刷新。
- **休市日**：A 股抓取 timor.tech 法定节假日、港股抓取香港 1823 公众假期、美股按 NYSE 规则本地计算（含周末补休）；结果缓存 `%LOCALAPPDATA%\Splitflap-quote\holidays-cache.json`（当前年 + 下一年，24 小时内不重复请求，断网沿用旧缓存）；倒计时跳过周末与休市日。不支持半日市 / 临时休市。

## 6. 外观

- **亮 / 暗主题**：右键菜单一键切换，自选、搜索、托盘跟着走。
- **圣诞限定皮肤**（右键 → 皮肤 → 圣诞限定）：松绿 + 暖金 + 奶油白配色（红涨绿跌不变）；票根缺口、小圣诞树、小鹿头 LIVE 点、暖金翻牌线、歪戴圣诞帽（裸眼 3D）、迷你胶囊与托盘同步；雪花飘落默认关。
- 皮肤与雪花记在 `%LOCALAPPDATA%\Splitflap-quote\settings.json`。

## 7. 交互一览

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
| | 再次启动 exe | 单实例唤回窗口 |

其他：拖动卡片移动窗口 · 双击搜索框换股 · 单击周期切换 · 滚轮缩放 K 线 · 自选区滚轮 / ↑↓ 翻页 · 单击自选行切换 · 右键菜单（切换亮/暗、自选增删、编辑 / 重新加载自选、趋势叠加、皮肤、桌宠、最小化到托盘、退出）。

## 8. 桌宠（可选，默认关闭）

纯 Electron 子应用（`pet-electron/`）：Python 主程序只做事件源 + 菜单设置下发，状态机 / 双窗口 / 拖拽 / 极简 / 眼睛 / 气泡 / 睡眠 / DND / 眩晕 / 位置记忆 / 会议 / HTTP 钩子 / 主题全在 Electron。关着时主程序行为与原来完全一致。

- **状态机**：优先级 `error > approval > success > working > editing > thinking > idle > sleeping`；最短显示时长 error 5s / approval 4s / success 3s / working·editing·thinking 1s / idle·sleeping 0.5s；行情事件映射到 thinking / idle / working / approval / error / success / editing / sleeping。
- **睡眠序列**：idle 60s → 打哈欠 3s → 打盹 20s → 倒下 1.5s → 睡；点击 / 拖拽起手 / 非 DND 事件唤醒并播 wake 1.5s；睡着不响应鼠标活动。收盘（`market.state` CLOSED）直接 sleeping。
- **DND（休眠 / 免打扰）**：跳过打哈欠 / 打盹直接睡、屏蔽事件；关闭播 wake。**会议模式**：隐藏 30 分 / 1 / 2 小时，隐藏 + 静默，可提前结束并立刻恢复交互。
- **交互**：单击 / 连点三次烦 / 双击问号 / 拖拽挤眼晃腿（锚点绝对锁、拖拽不钳制、松手钳制主屏四边对称）/ 3 秒 5 圈眩晕 5.5 秒 / 空闲随机动画（look / 吹泡泡 / 读书）/ 眼睛跟随。
- **气泡**：单击显示，📌 钉住，4 秒无操作收起；简略 248px / 详细 320px / 隐藏；重要提醒自动弹 6 秒；固定宽度、超宽截断。
- **极简 / 吸附**：蟹步走向最近边 → 抛物线跳出 → mini-enter → 贴边 mini-idle；拖边 25% 出屏吸附；吸附态点击跳出展开；贴左侧整体镜像；静止眼睛朝屏内、平移看移动方向、探头 / 展开后跟随鼠标；睡着时 mini-sleep 不招手不探头。
- **位置记忆**：`pet.pet_pos`，重启恢复并收进主屏 workArea。单屏锁定（仅主屏）。
- **本地 HTTP 钩子**（可选，默认关）：`pet.hook_port` > 0 时 `POST 127.0.0.1:<port>/state` 一条事件 JSON 驱动桌宠；走完整状态机（动画 + 气泡 + 自动弹），受优先级 / 时长 / DND / 会议约束，无 `data` 时气泡回退 `message`；无鉴权，仅绑定 127.0.0.1。
- **主题与扩展**：`pet-electron/theme/theme.json` + `pet-electron/assets/<主题>/`（`*.svg`、`mini/*.svg`、`accessories/`）；换主题 = 换目录 + 配置，不改代码；外部主题用 `pet.theme_dir`（重启生效）；`accessories` 装扮层已预留（第一版为空）。
- **开发模式**：`cd pet-electron && npm install`（Electron 二进制走 `ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/`）。

### 状态机细节

| 状态 | 触发 | 最短显示 | 动画素材 |
|---|---|---:|---|
| idle | 行情平稳 / 空闲 | 0.5s | `clawd-idle-follow.svg` |
| thinking | `quote.refresh.start` | 1s | `clawd-working-thinking.svg` |
| working | 10 秒内连续 2 次刷新 | 1s | `clawd-working-typing.svg`（分级 `clawd-headphones-groove` / `clawd-working-building`） |
| editing | `market.state` LIVE / `user.edit` | 1s | `clawd-designing.svg` |
| approval | `quote.threshold` warn / `signal.flip` | 4s | `clawd-notification.svg` |
| success | `quote.threshold` success | 3s | `clawd-happy.svg` |
| error | `quote.threshold` error / `quote.error` | 5s | `clawd-error.svg` |
| sleeping | 空闲睡眠 / `market.state` CLOSED / DND | 0.5s | `clawd-sleeping.svg` |

- **优先级**（高 → 低）：`error 7 > approval 6 > success 5 > working 4 > editing 3 > thinking 2 > idle 1 > sleeping 0`。
- **睡眠序列**：idle 60s → yawn 3s → drowsy 20s → collapse 1.5s → sleeping；点击 / 按下拖拽 / 非 DND 事件唤醒并播 wake 1.5s。
- **睡着不响应鼠标活动**：鼠标移动、悬停都不唤醒、不打断，眼睛也不跟随；只有点击 / 按下（拖拽起手）或非 DND 事件才醒。
- **DND**：跳过 yawn / drowsy 直接 sleeping，屏蔽事件；关闭时播 wake。**会议模式**隐藏并静默。
- **空闲随机**：idle 帧停 10 秒后随机播一个（look 6.5s / 吹泡泡 13.5s / 读书 14s），只换画面不改逻辑状态。

### 交互细节

- **单击**播 click-left / click-right 并切换气泡；1.5 秒内连点三次会烦（annoyed）；**双击**播 double（问号）。
- **拖拽**换成 react-drag（挤眼 `> <` + 晃腿），光标停手 1.2 秒回落 idle 帧。
- **转圈眩晕**：3 秒内连续转够 5 圈才晕（慢转、停顿后重转、来回甩都不算），晕 5.5 秒（不改逻辑状态，冷却 7 秒）。
- **眼睛**跟着鼠标转（SVG 用户坐标，最大偏移 3，身体 / 地面阴影按 0.33 / 0.3 跟着挪），眨眼和呼吸是 SVG 自带动画。
- **气泡**：单击显示，📌 钉住（不再自动收起），4 秒无操作收起；重要提醒自动弹 6 秒；固定宽度（简略 248px 一行 / 详细 320px 两行），超宽截断。

### 极简细节

- 三条进 mini 的路：菜单开关（蟹步走向最近边）、拖边 25% 出屏吸附（100ms 滑入）、吸附态点击跳出（350ms 抛物线）。
- **贴边方向**：贴右侧用素材原样、贴左侧整体镜像；**招手的手永远朝屏幕中心那一侧**。
- **眼睛方向**：静止朝屏内（贴左看右、贴右看左）；平移中看移动方向；落位（enter 动画）期间就已朝屏内；探头 / 展开后跟随鼠标。
- **mini 状态槽**：mini-idle / mini-enter / mini-enter-sleep / mini-crabwalk / mini-peek / mini-working / mini-alert / mini-happy / mini-sleep。
- 命中只算本体包围盒（主题 `hitBoxes`）：working 的电脑 / 代码窗、问号、金星、探头外溢、气泡都点不到。

### 实现要点

- **双窗口**：渲染窗永久 `setIgnoreMouseEvents(true)` 只显示；输入窗 hitWin = 本体包围盒接收 pointer 事件。所有钳制 / 贴边 / 展开落点 / 位置记忆都作用于 hitWin，渲染窗只同步。
- **拖拽**：按下记锚点，每帧 hitWin = 光标 − 锚点（绝对锁，1.5 DIP 死区）；拖拽中不 clamp，松手钳制到主屏 workArea 四边对称。
- **单屏锁定**：判边 / 钳制 / 贴边 / 位置记忆全用主屏 workArea（DIP 同源）。
- **主题**：`pet-electron/theme/theme.json` + `pet-electron/assets/<主题>/`（`*.svg`、`mini/*.svg`、`accessories/`）。换主题 = 换目录 + 配置，不改代码；外部主题用 `pet.theme_dir`（重启生效）。字段：`states.<状态>.file` / `minDisplaySec`、`priority`、`mini.states` / `mini.offsetRatio`、`idleAnimations`、`reactions`、`workingTiers`、`eye`、`hitBoxes`、`bubble`、`accessories`。
- **HTTP 钩子**：`pet.hook_port` > 0 时 `POST 127.0.0.1:<port>/state`，body 上限 64KB，解析失败 400；事件走同一状态机（动画 + 气泡 + 自动弹），受优先级 / 最短显示时长 / DND / 会议约束；无 `data` 时气泡回退 `message`。**无鉴权**，只靠 127.0.0.1；默认关闭。

配图与状态机总览见 [README 桌宠章节](../../README.zh-CN.md#桌宠可选)。

## 9. 设置与文件位置

| 文件 | 位置 |
|---|---|
| 设置（`pet` / 皮肤 / 雪花等） | `%LOCALAPPDATA%\Splitflap-quote\settings.json` |
| 自选列表 | `%LOCALAPPDATA%\Splitflap-quote\watchlist.json` |
| 休市日缓存 | `%LOCALAPPDATA%\Splitflap-quote\holidays-cache.json` |

## 10. 运行与打包

- 发行版：Windows 10 / 11（64 位），下载 Release 的 `Splitflap-quoteV2.0.exe` + `pet-electron.zip`（解压到同目录）即可；桌宠需要同目录的 `pet-electron/`。
- 源码运行：`pip install -r requirements.txt`；`python splitflap_quote.py [--symbol sh600519] [--watchlist ...] [--debug] [--dump-render out.png]`。
- 打包：`powershell -ExecutionPolicy Bypass -File .\build.ps1`（PyInstaller 主 exe + 拷贝 Electron 桌宠到 `dist\pet-electron\`）。

## 11. 已知限制

- 仅支持 Windows（Win32 API、tkinter、Windows 字体路径）。
- exe 未签名，首次运行 SmartScreen 需点「仍要运行」。
- 美股 5 日分时只有 5 分钟粒度；美股无盘前 / 盘后分时。
- 多市场状态不支持半日市 / 临时休市 / 交易所临时公告。
- 桌宠：仅主屏；换主题需重启桌宠；气泡宽度 / 行数由 CSS 控制；HTTP 钩子无鉴权；打包版只做启动 / 退出 + 钩子响应冒烟。
- 趋势信号、涨跌幅等均为行情展示，不构成投资建议。
