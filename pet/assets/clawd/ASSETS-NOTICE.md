# 角色素材说明

本目录是 Clawd 角色素材。**运行时用的是这里的 SVG**（桌宠进程用 pywebview / WebView2 直接渲染，
动画在 `pet/web/pet.css` 里自己写）。同目录的 PNG 和 `tools/svg2png.py` 是旧 Pillow 渲染层的遗留，
**运行时不再读取**，留着只为历史对照。

## SVG（当前）

由 clawd-on-desk 的 `assets/svg/` 里的 SVG 用 `tools/strip_svg.py` 剥掉 `<style>`（那是 AGPL 的动画代码）
得到，只留角色几何。重新生成：

    python tools/strip_svg.py        # 读 _raw_clawd_svg/，写 pet/assets/clawd/*.svg

| 运行时帧 | 源 SVG |
|---|---|
| idle.svg | clawd-idle-follow.svg |
| idle_look.svg | clawd-idle-look.svg |
| idle_bubble.svg | clawd-idle-bubble.svg |
| idle_reading.svg | clawd-idle-reading.svg |
| thinking.svg | clawd-working-ultrathink.svg |
| working.svg | clawd-working-typing.svg |
| editing.svg | clawd-designing.svg |
| approval.svg | clawd-mini-alert.svg |
| error.svg | clawd-error.svg |
| success.svg | clawd-about-hero.svg |
| sleeping.svg | clawd-sleeping.svg |
| react.svg | clawd-idle-bubble.svg |
| dizzy.svg | clawd-dizzy.svg |
| drag.svg | clawd-react-drag.svg |
| mini.svg | clawd-mini-idle.svg |

- 素材和页面从 `sys._MEIPASS`（打包后）或 `pet/`（源码运行）读，见 `pet/window.py:_res`。
- 打包别删 `build.ps1` 里的 `--add-data pet\assets` / `--add-data pet\web`：去掉后桌宠进程读不到素材和页面，
  起不来（主程序本身不受影响，只是桌宠出不来）。
- Clawd 角色素材归 Anthropic 所有，本项目是非官方粉丝项目，素材**不在 MIT 许可范围内**。
- 本仓库只放 Clawd，不打包 Calico / Cloudling / 哈希仙人 / 鲸鱼娘等其他角色素材。
- 桌宠模块的行为设计参考了 clawd-on-desk（AGPL），代码为独立实现，未复制其源码。
- 换成原创角色：把 SVG 放进任意目录，改 `pet/config.py` 的 `theme.dir` / `theme.frames`
  （或写进 `%LOCALAPPDATA%\Splitflap-quote\settings.json` 的 `pet.theme`）。眼睛追踪靠 SVG 里的
  `#eyes-js` / `.eyes-*` 元素自动识别（见 `pet/web/pet.js:markEyes`），没有可追踪的眼睛就那样放着，不追踪。

## PNG（旧，运行时不用）

`tools/svg2png.py`（resvg-py，构建期工具，不在 `requirements.txt` 里）当年把同一批 SVG 转成 288×288 PNG，
统一裁剪框 `viewBox="-7.5 -8 32 32"`。现在没有代码读它们。
