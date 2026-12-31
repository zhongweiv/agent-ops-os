---
name: mobile-content-formatting
description: Apply when drafting, formatting, illustrating, or saving mobile-first 375px long-form articles, social image carousels, or rich-text editor drafts.
---

# 手机端 375px 长文与卡片排版硬规范

1. **标题与前 3 秒钩子**：标题直击真实收益或踩坑排雷，控在手机列表 2 行内不截断；首屏直入「痛点 + 结论要点」，禁止空话开篇。
2. **短段呼吸感**：正文 `15px`、`line-height: 1.75`、单段 `2–3` 行（约 `55–85` 字），只加粗核心数值与结论；每 `400–600` 字至少 1 个清晰视觉锚点或代码块。
3. **禁宽表与防塌缩**：禁 4 列及以上宽表横向溢出；在富文本/ProseMirror 编辑器中注入多行文本时逐段真实回车（严禁一次性注入 `\n` 被吞换行）。
4. **代码块左对齐保缩进**：显式设置 `text-align: left; letter-spacing: 0; white-space: pre; overflow-x: auto;` 并使用显式 `<br/>` 与 `&nbsp;` 缩进，单行尽量控在 `<=44` 等宽字符内防手机端乱折。
5. **不劈价格与消灭孤字行**：价格与型号短语使用 `white-space: nowrap` 或分层排布；`375px` 预检微调段尾 1–2 字孤行；长 URL 单独成行 `word-break: break-all`。
6. **自定义摘要与原文入口**：保存草稿前显式填满完整一句话摘要（防平台自动截断断词），并核验后台「原文链接」字段真实生效。
7. **长文与配套竖卡联动**：先在本地备齐配套 `3:4` 竖卡与短文，待长文正式发表后再优化关联竖卡贴图草稿以保留原长文回流入口。
