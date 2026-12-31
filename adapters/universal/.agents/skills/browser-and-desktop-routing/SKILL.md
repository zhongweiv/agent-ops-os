---
name: browser-and-desktop-routing
description: Apply when interacting with web pages or native desktop GUI applications; prioritizes CLI/API, routes browser and desktop MCP tools with fallback, and avoids spawning transient MCP subprocesses.
---

# Browser & Desktop Tool Routing with Automatic Fallback

1. **CLI/API first**: Use shell/CLI/API when faster and safer. For live web pages and debugging prefer persistent browser MCP tools (e.g., `chrome-devtools`); for native desktop GUIs prefer accessibility-tree drivers (e.g., `cua-driver`).
2. **Autonomous fallback**: On connection failure, errors, or non-interactive elements, switch smoothly to fallback channels (alternate browser MCP / built-in browser subagent / background UIA -> foreground coordinates). Pause for the user only on login/2FA, payments, CAPTCHAs, or irreversible external writes.
3. **Never spawn transient browser MCP subprocesses in scripts**: Reuse persistent MCP connections; never launch/kill debug-bridge subprocesses from terminal scripts (which triggers repeated browser debug-permission popups).
4. **Escalate upload blocks cleanly**: If multi-channel upload still fails, stop retrying and follow [manual-upload-shortcut.md](../manual-upload-shortcut/SKILL.md) to hand off cleanly.
