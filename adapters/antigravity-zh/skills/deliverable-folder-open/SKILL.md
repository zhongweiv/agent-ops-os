---
name: deliverable-folder-open
description: Apply on Windows after finalizing user-facing deliverables (docs, tables, images, export bundles) to reveal the primary deliverable in File Explorer.
---

# 自动弹出文件管理器定位主交付文件

- 在 Windows 环境下，每当完成并定稿需要用户查看、复制或外发给同事的主交付文件（方案文档、架构/部署手册、表格、成品图片、导出包等）后，自动打开文件管理器并高亮选中主交付文件（同次多文件只弹 1 个窗口）：
  ```powershell
  Start-Process explorer.exe -ArgumentList '/select,"<主交付文件绝对路径>"'
  ```
- **不要弹窗的场景**：日常多轮小幅改代码、写入临时测试/草稿文件或纯讨论问答。
- 若用户明确说明不需要弹窗则跳过。
