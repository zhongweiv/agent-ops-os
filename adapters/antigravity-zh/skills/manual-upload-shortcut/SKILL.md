---
name: manual-upload-shortcut
description: Apply when a file upload or final browser click requires manual user interaction due to security, CAPTCHA, or auth limits; prepare to 99%, stage files flat, and give a copyable path block.
---

# 最小化用户介入与手动上传直达规范

1. **做到 99% 再交棒**：绝不提前停在上一步甩给用户一串操作；先把跳转目标页、弹窗、参数、文案/提示词全部填好备齐，仅留 1–2 次无法自动化的鼠标点击给用户。
2. **手动上传路径直达**：
   - 不假定终端剪贴板命令能透传用户桌面剪贴板。
   - 把当次待传文件按顺序编号放入单一平铺目录（如 `READY-TO-UPLOAD`）。
   - 尝试弹出系统文件管理器定位第一个文件，并在回复中单独提供极简 `text` 代码块写出绝对路径，供用户一键复制粘贴跳转。
