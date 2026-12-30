"""桌宠模块（可选，默认关闭）。

主程序侧只剩：事件源（emit/set_cfg）+ IPC + 钉光标守护；桌宠本体
（状态机/窗口/交互/坐标）全部在独立 Electron 子应用 pet-electron/ 里。
代码为独立实现（MIT）；Clawd 角色素材归 Anthropic，
不在 MIT 范围内，见 pet-electron/assets/clawd/ASSETS-NOTICE.md。
"""
