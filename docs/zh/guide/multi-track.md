# 多线协作与零复制工单总线

AgentOps OS 把调度、编码、排障与运营拆进清晰的分线角色，让多对话并行提速而不互相踩踏。

## 三条核心铁律

1. **总控唯一建线**：先立并置顶 `【总控】`，其余一切专职分线或特性分支一律由 `【总控】` 统一创建、查重与登记看板。
2. **主仓唯一写权**：同一时间只有 `【开发】` 可修改主仓并执行发布；多期大功能经批准后放入独立 `git worktree` 与特性分支（`【特性·短名】`）。
3. **接单必先审核**：`【开发】` 接任何单前先 `git fetch` 并查实时源码、调用方与配置。涉及架构、DDL、计费、鉴权、API 契约或大改版时，先暂停走双盲评审再动手。

## 3 档预设自适应各类项目

| 预设 | 适用范围 | 默认角色 | 验收重点 |
| --- | --- | --- | --- |
| `minimal` | CLI 工具、脚本、库 | `【总控】`、`【开发】` | 退出码、`--dry-run`、跨平台路径、SemVer |
| `engineering` | 网页、App、桌面端、游戏、后端 | 双主线 + 按需 `排障 / 基建 / 特性分支` | 多视口双主题 CLS、安全区、HiDPI、帧率与存档、`-race` 与增量 DDL |
| `full-ops` | 商业 SaaS 与增长团队 | 再按需启用 `运营 / 搜索 / 渠道 / 广告 / 邮箱` | 每日止损、发文先审稿、退信防护 |

`agentops init` 支持向下扫描 1 层子目录识别多仓工作区（Nested Git Repo），自动选择准确预设。

## 零复制工单总线（`ticket_bus.py`）

持久化状态机位于 `.local/bus/REQ-XX.json`（已被 `.gitignore` 忽略）：

```text
OPEN -> AUDITED -> APPROVED -> DONE -> VERIFIED -> CLOSED
  （任意未结状态可转入 BLOCKED，解除后继续推进）
```

| 档位 | 适用环境 | 传话方式 |
| --- | --- | --- |
| **档位 A** | Antigravity 常驻分线 | 写 `.local/bus/REQ-XX.json` 并直调 `ANTIGRAVITY_AGENTAPI_EXE`（UTF-8 无损）实时唤醒对方对话 |
| **档位 B** | 单次并行冲刺 | 使用原生 `/swarm`（共享消息板）或 `run_workflow`（结构化返回） |
| **档位 C** | Claude Code / Codex / Cursor / Gemini CLI | 复用同一份 `.local/bus/REQ-XX.json`，跨窗仅需粘贴 1 句 `Read .local/bus/REQ-XX.json` |

## 动态语义同步看板

`agentops send` / `transition` / `reply` / `close` 会按标题语义自动识别 `.local/control-tower.md` 中真正的工单台账章节（匹配 `跨线`+`需求`/`工单`/`台账`、`REQ-XX`、`Request Ledger`、`Ticket Bus`），并自动适配原表实际列数（5 列或 6 列），**绝不覆盖或破坏任何无关章节（如广告、SEO 或运营进度）**。

通过 `--id` 支持 `REQ-A31`、`retry-backoff-fix` 等自定义安全编号；不传 `--id` 时自动递增纯数字 `REQ-01`、`REQ-02`。长多行中文推荐使用 `--body-file` / `--summary-file` 彻底避开 Shell 引号转义；若回复未先走 `send` 的历史临时单，直接向 `reply` 传入 `--from <自> --to <收>` 即可自动建单并直推唤醒对方。

## 完整闭环示例

```sh
# 1. 总控派单（UTF-8 文件正文避开多行引号转义）
agentops send --project . --from coordinator --to dev \
  --title "修复 Webhook 超时" --mode plan-only \
  --body-file ./ticket.md

# 2. 开发审出契约风险并暂停回执
agentops transition --project . --id REQ-01 --state AUDITED \
  --note "移动端仍在解析旧状态字段。"

# 3. 总控批准修正方案
agentops transition --project . --id REQ-01 --state APPROVED \
  --note "批准双字段兼容发布。"

# 4. 开发完工提交证据回执
agentops reply --project . --id REQ-01 --status DONE \
  --sha abc1234 --tests "pytest 24/24" --summary-file ./receipt.md

# 5. 总控独立复审后结项
agentops close --project . --id REQ-01 --note "diff 与测试均已复核。"
```

!!! warning "高危审批绝不绕过"
    自动直推仅负责唤醒目标对话，删资源、外发消息、支付或权限变更仍须你本人确认。
