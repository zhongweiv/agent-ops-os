# 项目生命周期规范：全品类开局、老项目重构、四区防打架与零复制工单

[English](./PROJECT_LIFECYCLE.md) | [简体中文](./PROJECT_LIFECYCLE.zh-CN.md)

AgentOps OS 用 3 条硬契约让任何类型的项目（网页、移动 App、桌面端、游戏、后端服务、CLI 工具）在多对话并行时始终井井有条：

1. **总控唯一建线**：先立 `【总控】`，其余一切分线一律由 `【总控】` 统一创建、查重与登记看板。
2. **四区物理目录隔离**：全局规范、个人习惯、项目团队规范、本机私有态分目录存放，升级永不覆盖、规则互不打架。
3. **零复制工单总线**：用 `.local/bus/REQ-XX.json` 状态机 + `agentapi send-message` 自动直推替代手动来回粘贴长提示词。

## 1. 四区规范目录契约（彻底防打架）

| 分区 | 规范目录 | 维护主体 | 是否入 Git | 裁决优先级 |
| --- | --- | --- | --- | --- |
| **Zone 1 · 全局上游 OS** | `~/.agent-ops-os/repo/`（编译至各端插件/托管块） | 上游 `AgentOps OS` | 否 | **1（基线）** |
| **Zone 2 · 个人全局习惯层** | `~/.agent-ops-os/local-rules/`（`personal-rules.md`、`evolution-local.md`、`profile.json`） | 开发者个人 | 否 | **2** |
| **Zone 3 · 项目团队自定义规范** | `<project>/.agentops/rules/`（`project-rules.md`）+ 薄索引 `<project>/AGENTS.md` + `DESIGN.md` | 项目团队共享 | **是** | **3** |
| **Zone 4 · 项目本机私有态** | `<project>/.local/`（`control-tower.md`、`bus/REQ-XX.json`、`overrides.md`、`evolution-local.md`） | 本机私有 | **严禁入库** | **4（最高本地态）** |

零密钥泄露、删资源/付费/外发必确认、对话可逆归档禁误删等**安全底线在任何更高分区均不可降级**。

## 2. 3 档预设适配 6 类项目

| 预设 | 适用场景 | 启用角色 |
| --- | --- | --- |
| `minimal` | CLI 工具、脚本、库、个人小项目 | `【总控】 + 【开发】` |
| `engineering` | 网页、移动 App、桌面端、游戏、后端接口 | 双主线 + 按需 `排障 / 基建 / 特性分支` |
| `full-ops` | 完整商业 SaaS 产品 + 增长运营 | 再按需开启 `运营 / 搜索 / 渠道 / 广告 / 邮箱` |

`bootstrap_project.py` 会自动识别 `game` / `mobile` / `desktop` / `web` / `backend` / `cli` 并写入对应验收基线。

## 3. 核心命令速查

```sh
# 新项目一键开局（技能自带脚本可脱离全局 repo 独立运行）
python ./scripts/bootstrap_project.py init --project . --lang zh --preset auto --with-design --apply

# 老项目无损体检与重构（先出只读迁移对照表，零永久删除）
python ./scripts/bootstrap_project.py refactor --project . --lang zh
python ./scripts/bootstrap_project.py refactor --project . --lang zh --apply

# 总控按需增开新分线
python ./scripts/bootstrap_project.py spawn --role debug --project . --lang zh --apply

# 零复制跨线工单派发与确定性闭环核查
python ./scripts/ticket_bus.py send --project . --from coordinator --to dev --title "修复重试退避" --mode commit-push --body "先核实时代码与调用方。"
python ./scripts/ticket_bus.py status --project . --open-only --stale-hours 24

# 1 秒体检（含跨区规则冲突、AGENTS.md 膨胀、.local 防误入库检查）
python ./scripts/bootstrap_project.py doctor --project .
```

## 4. 9 客户端兼容说明

- **Antigravity**：原生对接 `ConversationService` 与 `agentapi send-message`，全自动建线、重构、传票与回执。
- **Claude Code / OpenAI Codex CLI / Cursor / Gemini CLI / Windsurf / GitHub Copilot / Cline / OpenCode**：托管块幂等自动加载 + `.local/bootstrap-prompts/` 卡片 + 1 句话接力 `.local/bus/REQ-XX.json`。
