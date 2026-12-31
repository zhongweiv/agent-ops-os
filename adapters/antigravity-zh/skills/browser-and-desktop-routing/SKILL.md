---
name: browser-and-desktop-routing
description: Apply when interacting with web pages or native desktop GUI applications; prioritizes CLI/API, routes browser and desktop MCP tools with fallback, and avoids spawning transient MCP subprocesses.
---

# 浏览器与桌面操控路由及自动兜底规范

1. **默认分工与效率优先**：能用 CLI / 脚本 / API 更稳更快完成的任务直接走命令行；外部网页调试优先常驻浏览器 MCP（如 `chrome-devtools`），桌面 GUI 优先无障碍树驱动工具（如 `cua-driver`）。
2. **多通道自主兜底**：首选工具连接失败或元素不可交互时，主动切换备选通道（不同浏览器 MCP / 内置浏览器子代理 / 后台 UIA -> 前台坐标）；仅遇登录/2FA、支付、CAPTCHA 或对外发帖/发信/删除等不可逆操作时暂停请用户接管。
3. **严禁脚本反复临时起停浏览器 MCP 子进程**：操控浏览器一律复用常驻长连接，严禁在终端脚本里反复拉起并销毁调试桥子进程触发浏览器「允许调试」闪窗。
4. **上传受阻及时优雅交棒**：多通道仍受阻时立即停止重试，按 [manual-upload-shortcut.md](../manual-upload-shortcut/SKILL.md) 备齐表单、平铺目录与路径复制块交用户亲点。
