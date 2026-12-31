---
name: agentops-bus
description: >-
  零复制跨线工单状态机（`.local/bus/REQ-XX.json`），在 Antigravity 中自动通过
  `agentapi send-message` 直推唤醒目标分线并回执闭环，在跨客户端下退化为 1 句话接力。
  用于跨线派单、回执、查未闭环工单与告别手动复制长提示词。
---

# `agentops-bus` · 零复制跨线工单总线

用本地持久化状态机 `.local/bus/REQ-XX.json`（`OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED` / `BLOCKED`）取代反复复制粘贴长提示词，并自动同步 `.local/control-tower.md`。

优先直接运行技能自带的独立脚本 `./scripts/ticket_bus.py`（兜底 `~/.agent-ops-os/repo/scripts/ticket_bus.py`）。

## 一、三档自动传话策略

1. **Antigravity 常驻分线直推（默认免复制）**：`send` / `transition` / `reply` 自动调用 `agentapi send-message` 推送并唤醒目标对话（若目标线触发高危审批/外发/支付仍会按安全规则等你确认）。
2. **单次大任务并发冲刺**：使用原生 `/swarm`（共享消息板自动唤醒）或 `run_workflow`（强 JSON 结构化返回）。
3. **跨客户端兜底（Claude Code / Codex / Cursor / Gemini CLI）**：复用同一份 `.local/bus/REQ-XX.json`，只需发 1 句 `执行 .local/bus/REQ-XX.json`，不必粘贴整屏长文。

## 二、核心命令速查

```sh
# 发起工单 + 同步看板 + 自动推送唤醒对方
python ./scripts/ticket_bus.py send --project . --from coordinator --to dev \
  --title "修复重试退避" --mode commit-push --body "先核实时代码与调用方，补齐单测。"

# 承接方审出隐患暂停回执
python ./scripts/ticket_bus.py transition --project . --id REQ-02 --state AUDITED --note "发现调用方字段不匹配"

# 承接方完工回执（自动推回发起方）
python ./scripts/ticket_bus.py reply --project . --id REQ-02 --status DONE --sha abc1234 --tests "pytest 12/12" --summary "已核验通过"

# 发起方复审通过后结项
python ./scripts/ticket_bus.py close --project . --id REQ-02 --note "diff 与实测均通过"

# 100% 确定性查未闭环/超期工单（告别翻聊天猜）
python ./scripts/ticket_bus.py status --project . --open-only --stale-hours 24
```

无会话 ID 的纯手动场景仍遵守 [copyable-prompts-codeblock.md](../copyable-prompts-codeblock/SKILL.md)。
