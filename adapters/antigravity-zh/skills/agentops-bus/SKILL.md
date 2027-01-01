---
name: agentops-bus
description: >-
  零复制跨线工单状态机（`.local/bus/REQ-XX.json`），在 Antigravity 中自动通过
  `agentapi send-message` 直推唤醒目标分线并回执闭环，在跨客户端下退化为 1 句话接力。
  用于跨线派单、回执、查未闭环工单与告别手动复制长提示词。
---

# `agentops-bus` · 零复制跨线工单总线

用本地持久化状态机 `.local/bus/REQ-XX.json`（`OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED` / `BLOCKED`）取代反复复制粘贴长提示词，并自动同步 `.local/control-tower.md`。

优先使用全局统一 `agentops` 命令（`~/.agent-ops-os/bin/agentops` 或 `agentops.cmd`）；无全局安装时可运行技能自带脚本 `./scripts/ticket_bus.py`。

## 一、三档自动传话策略

1. **Antigravity 常驻分线直推（默认免复制）**：`send` / `transition` / `reply` 自动调用 `agentapi send-message` 推送并唤醒目标对话（若目标线触发高危审批/外发/支付仍会按安全规则等你确认）。
2. **单次大任务并发冲刺**：使用原生 `/swarm`（共享消息板自动唤醒）或 `run_workflow`（强 JSON 结构化返回）。
3. **跨客户端兜底（Claude Code / Codex / Cursor / Gemini CLI）**：复用同一份 `.local/bus/REQ-XX.json`，只需发 1 句 `执行 agentops show --id REQ-XX`（因 `.local/` 在 `.gitignore` 中，优先用 `agentops show` 而非 `read_file`），不必粘贴整屏长文。

## 二、核心命令速查

```sh
# 发起工单（支持 --body-file 避开多行引号转义，支持自定义 REQ-A31 或安全 slug）+ 同步看板 + 原生直推唤醒对方
agentops send --project . --from coordinator --to dev \
  --title "修复重试退避" --mode commit-push --body-file ./ticket.md

# 承接方审出隐患暂停回执
agentops transition --project . --id REQ-02 --state AUDITED --note "发现调用方字段不匹配"

# 承接方完工回执（历史/临时单未先 send 时补 --from <自> --to <收> 自动建单并直推）
agentops reply --project . --id retry-backoff-fix --from dev --to coordinator \
  --status DONE --sha abc1234 --tests "pytest 12/12" --summary-file ./receipt.md

# 读取完整工单详情（即使 IDE read_file 跳过被 .gitignore 忽略的 .local/ 也可直读）
agentops show --project . --id REQ-01

# 发起方复审通过后结项
agentops close --project . --id retry-backoff-fix --note "diff 与实测均通过"

# 在主工作区分线补推 pending_relay 工单（例如定时巡检跨项目隔离留盘的工单）
agentops relay --project .

# 100% 确定性查全部未闭环/超期工单（扫描 *.json，告别翻聊天猜）
agentops status --project . --open-only --stale-hours 24
```

无会话 ID 的纯手动场景仍遵守 [copyable-prompts-codeblock](../copyable-prompts-codeblock/SKILL.md)。
