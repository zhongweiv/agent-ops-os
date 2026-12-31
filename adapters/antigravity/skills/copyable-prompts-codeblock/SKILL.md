---
name: copyable-prompts-codeblock
description: Always apply when delivering copy-paste text such as cross-track prompts, handover tickets, receipts, emails, social posts, notices, or config snippets.
---

# Always Wrap Copyable Text in Fenced Code Blocks

- Wrap any text meant to be copied and forwarded (cross-track prompts, receipts, emails, replies, social posts, notices, config snippets) in a standalone fenced Markdown code block (`text` / `markdown`) so the UI provides a one-click copy button.
- Never place copy-paste payloads in `>` blockquotes or plain paragraphs.
- Keep only pure ready-to-paste text inside the block — no preamble, quotes, or extra commentary.
- **Cross-track handover ticket & receipt format**:
  - **Line immediately above the block**: `[Open: <Target Role Name>](conversation://<id>) | Timing: Send now (or: Wave 2 - after [<Role>] receipt) | ID: <REQ-XX/slug> (add: Supersedes HH:mm draft when replacing an unsent prompt)`.
  - **Line 1 inside the block**:
    - Outgoing: `[Cross-Track Handover | YYYY-MM-DD HH:mm | <From> -> <To> | <ID> | Mode: <mode>]`
    - Returning: `[Cross-Track Receipt | YYYY-MM-DD HH:mm | <From> -> <To> | <ID> | Status: <outcome>]`
  - **Merge unsent items**: Combine multiple unsent items targeting the same conversation into 1 fresh ticket marked `Merged earlier unsent items`.
  - **Mandatory return receipts**: Proactively emit a direct-linked receipt block back to every requester upon completion or blocker; no receipt means not closed.
