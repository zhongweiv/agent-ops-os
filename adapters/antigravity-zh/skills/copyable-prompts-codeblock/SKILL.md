---
name: copyable-prompts-codeblock
description: Always apply when delivering copy-paste text such as cross-track prompts, handover tickets, receipts, emails, social posts, notices, or config snippets.
---

# 供用户复制转发的内容一律使用代码块包裹

- 凡提供给用户直接复制、粘贴、转发给其他分线/对话、客户或同事的指令、草稿、社媒文案、公告或配置片段，**一律使用独立 Markdown 围栏代码块包裹**（如 `text` / `markdown`），确保界面自带一键复制按钮。
- 严禁使用 `>` 引用块或普通段落承载待复制正文。
- 代码块内只保留纯净可直接粘贴的正文，不夹杂多余解释、引号或引导词。
- **跨线交接必附时间、直达入口与票据头**：
  - **代码块正上方一行**：`[点击直达：<目标对话规范名>](conversation://<id>) ｜ 时机：立即转发（或：第2波·等【XX】回执后再发）｜ 单号：<REQ-XX/短主题>（替换未发旧版加：覆盖 HH:mm 旧版）`。
  - **代码块内第 1 行**：发起用 `【跨线交接｜YYYY-MM-DD HH:mm｜<来源2字>发往<目标2字>｜<单号/短主题>｜模式：<执行模式>】`；回执用 `【跨线回执｜YYYY-MM-DD HH:mm｜<来源2字>回执<目标2字>｜<单号/短主题>｜状态：<结论>】`。
  - **同目标合并**：发往同一对话有多条未发事项时，合并为 1 张新票据并注明 `已合并此前未发事项`。
  - **办完必回执**：承接跨线单完成或遇阻时，主动输出发回发起线的回执代码块（正上方附发起线直达链接），未回执不算闭环。
