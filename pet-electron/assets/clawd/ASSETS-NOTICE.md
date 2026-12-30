# 角色素材说明

本目录是 Clawd 角色素材。**运行时直接用这里的原始 SVG（未做任何修改）**：呼吸、眨眼、摆臂和
各状态的小剧场都来自每个 SVG 内嵌的 `<style>`，桌宠只负责换帧、平移 `#eyes-js` / `#body-js` /
`#shadow-js`（眼睛跟随）和量命中矩形（命中框配置见 `pet-electron/theme/theme.json`）。同目录的 PNG 是旧 Pillow
渲染层的遗留，**运行时不再读取**。

## SVG（当前）

文件名保持原样。`pet-electron/theme/theme.json` 决定哪个状态用哪张：

| 用途 | 文件 |
|---|---|
| 状态帧 | clawd-idle-follow / clawd-working-thinking / clawd-working-typing / clawd-designing / clawd-notification / clawd-error / clawd-happy / clawd-sleeping / clawd-idle-doze / clawd-dizzy |
| 空闲动画 | clawd-idle-look（6.5s）/ clawd-idle-bubble（13.5s，靠右时镜像）/ clawd-idle-reading（14s） |
| 点击 / 双击 / 拖拽 | clawd-react-left（2.5s）/ clawd-react-right（2.5s）/ clawd-react-annoyed（3.5s）/ clawd-react-double + clawd-react-double-jump（3.5s）/ clawd-react-drag |
| 睡眠过渡 | clawd-idle-yawn（3s）/ clawd-collapse-sleep（1.5s）/ clawd-wake（1.5s） |
| 忙碌分级 | clawd-working-typing（1）/ clawd-headphones-groove（2）/ clawd-working-building（3+） |
| 空闲彩蛋（当前版本未启用） | clawd-outlaw-bender |
| 贴边 mini | clawd-mini-idle / clawd-mini-typing / clawd-mini-alert / clawd-mini-happy / clawd-mini-sleep / clawd-mini-enter-sleep |

节奏参数（idle 时长、reactions 时长、mini 的 `offsetRatio 0.486`、眼睛 `maxOffset 3`、命中框、优先级、
最短显示时长）写在 `pet-electron/theme/theme.json` 里。

- 素材由 Electron 子应用（`pet-electron/`）在启动时按主题配置读取：开发模式读
  `pet-electron/assets/clawd/`（mini 帧在 `mini/`），打包版读 `resources/assets/clawd/`
  （electron-builder 的 `extraResources` 拷进去的）。主题配置见 `pet-electron/theme/theme.json`。

## 许可

- **代码**（`pet/`、`pet-electron/`、`tools/`、主程序里的桌宠钩子）：MIT。状态机、IPC、窗口、渲染层
  都是独立实现；状态机与动画规则按公开行为与通用设计自行实现。
- **Clawd SVG 素材及其内嵌的动画样式**：角色版权归 Anthropic / 原作者。它们**不在 MIT 范围内**；
  本项目是非官方粉丝项目，与 Anthropic 无关联、未获其背书。Clawd 像素画参考自 clawd-tank
  (https://github.com/marciogranzotto/clawd-tank) by @marciogranzotto。
- 仓库里只放 Clawd，不打包其他角色素材。
- 换成原创角色：把 SVG 放进任意主题目录（`theme.json` + `assets/<主题>/`），改 `theme.json` 的
  `states` / `mini.states` / `idleAnimations` / `reactions`，把目录路径写进
  `%LOCALAPPDATA%\Splitflap-quote\settings.json` 的 `pet.theme_dir` 后重启桌宠（详见 README 的主题章节）。
  眼睛跟随靠 SVG 里的 `#eyes-js`，身体和阴影靠 `#body-js` / `#shadow-js`；没有这些 id 就只换帧、不跟随。

## 可选：静态素材

`tools/strip_svg.py` 把同一批 SVG 剥掉 `<style>` 只留几何，输出到 `pet-electron/assets/clawd-static/`
（**不会覆盖运行时素材**）。运行时用不到它，只有想要静态图时才跑。

## PNG（旧，运行时不用）

`tools/svg2png.py`（resvg-py，构建期工具，不在 `requirements.txt` 里）当年把同一批 SVG 转成 288×288 PNG。
现在没有代码读它们。
