---
name: copyable-prompts-codeblock
description: Always apply when delivering copy-paste text such as cross-track prompts, handover tickets, receipts, emails, social posts, notices, or config snippets.
---

# Always Wrap Copyable Text in Fenced Code Blocks

- **Do NOT use this rule for same-project Antigravity handovers or receipts**: Run `agentops send` / `reply` (see [agentops-bus.md](../agentops-bus/SKILL.md)) to wake the target track directly first. Use fenced Markdown code blocks (`text` / `markdown`) **only** when direct push fails, relaying across different IDEs, or delivering external emails/replies/social posts/notices/config snippets.
- Never place copy-paste payloads in `>` blockquotes or plain paragraphs.
- Keep only pure ready-to-paste text inside the block — no preamble, quotes, or extra commentary.
- **Fallback cross-track ticket & receipt format (only when direct push fails or cross-IDE)**:
  - **Line immediately above the block**: `[Open: <Target Role Name>](conversation://<id>) | Timing: Send now (or: Wave 2 - after [<Role>] receipt) | ID: <REQ-XX/slug> (add: Supersedes HH:mm draft when replacing an unsent prompt)`.
  - **Line 1 inside the block**:
    - Outgoing: `[Cross-Track Handover | YYYY-MM-DD HH:mm | <From> -> <To> | <ID> | Mode: <mode>]`
    - Returning: `[Cross-Track Receipt | YYYY-MM-DD HH:mm | <From> -> <To> | <ID> | Status: <outcome>]`
  - **Merge unsent items**: Combine multiple unsent items targeting the same conversation into 1 fresh ticket marked `Merged earlier unsent items`.
  - **Mandatory return receipts**: Proactively emit a direct-linked receipt block back to every requester upon completion or blocker; no receipt means not closed.
