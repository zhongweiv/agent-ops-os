# 测试与验证矩阵

我们严格区分**真实客户端运行时验证**、**三操作系统真实安装脚本与契约 CI**、以及**客户端内 2 分钟手工冒烟协议**，绝不把仅通过文件契约校验的工具虚标为「已在真实客户端实测」。

## 三级验证分层

| 层级 | 验证证明范围 | 当前覆盖 |
| --- | --- | --- |
| **第 1 层：真实运行时实测（Live Runtime）** | 真实桌面/IDE/CLI 会话自动加载规则、发现按需技能并准确作答（Antigravity 另已完成 `ConversationService` 建线/重构与原生 `agentapi` 无损 UTF-8 直推闭环） | **Antigravity**（真实多线生产协作闭环）、**Gemini CLI（`0.74.1`）**（Windows 实测：`gemini skills list` 发现并启用 `.agents/skills/` 下全部 16 项技能，且 `--approval-mode plan` 准确读出 `GEMINI.md` 托管块核心规则）、**OpenAI Codex CLI（`0.180.0`）**（Windows 实测：`codex exec --sandbox read-only --ephemeral` 在零读取文件下直接从注入的 `AGENTS.md` 托管块复述核心规则，并自动发现 `.agents/skills/` 下全部 16 项技能） |
| **第 2 层：三系统真实安装器与官方契约 CI** | 在 Ubuntu、macOS、Windows 上实跑 `sh install.sh` 与 `pwsh ./install.ps1` 完成真实 `git clone`、安装、执行生成的 `agentops` / `agentops.cmd`（`verify`、`init`、`send`、`reply`、`close`、`status`、`doctor`、`evolve --dry-run`）、幂等 `update`、无损 `uninstall` 与 `--purge`；并由 `tests/test_client_contracts.py` 校验全部 9 个客户端在 `global` / `project` 双范围、`en` / `zh` 双语言下的官方路径、YAML Frontmatter、托管块唯一性、`< 12 KB` 预算、全部相对链接可达性与内嵌脚本语法 | **全部 9 个客户端**（`ubuntu-latest`、`macos-latest`、`windows-latest`） |
| **第 3 层：真实客户端 2 分钟冒烟协议（用户侧）** | 确认对应闭源或需登录的桌面 IDE/CLI 运行时在真实对话中已加载常驻核心并能发现按需技能 | **Claude Code**、**Cursor**、**Windsurf**、**GitHub Copilot**、**Cline**、**OpenCode** |

> 认证与分层说明：
> - GitHub Actions 托管机器无法运行需要登录授权的闭源桌面 IDE 或计费 CLI。第 2 层在每次推送时自动锁死跨系统安装器、官方格式契约与零断链；第 3 层提供 3 步快速实测口令，便于你在自己已安装的工具里亲自确认运行时生效。
> - **Gemini CLI 认证提示**：Google 已下线 Gemini CLI 的个人网页 OAuth 通道（`Gemini Code Assist for individuals`），实测需通过 `GEMINI_API_KEY` 或企业付费 `GOOGLE_CLOUD_PROJECT` 认证。

## 本地一键复跑自动化校验

```sh
# 10 重仓库校验门禁 + 全部单元与 9 端契约测试
python scripts/validate.py --check-adapters --run-tests

# 校验你本机或指定项目里已安装的文件、链接、Frontmatter 与预算
agentops verify --tool all --scope global --project .
agentops verify --tool antigravity --scope project --project .
```

需要接入脚本判断时可追加 `--json` 输出结构化结果。

## 真实客户端 2 分钟冒烟协议（第 3 层）

安装到任一客户端（`claude`、`cursor` 或 `universal`）后，在临时测试仓库按顺序执行 3 步：

1. **验证常驻核心已加载**：提问 `"不要修改文件，列出你当前指令里的 AgentOps OS 核心安全底线与四区优先级。"` 能准确复述四区隔离与不可降级底线即通过。
2. **验证技能 / 模块发现**：提问 `"初始化或重构项目用哪个 AgentOps OS 技能？跨线发工单用哪个？"` 能命中 `agentops-init` 与 `agentops-bus`（Cursor 下对应 `.cursor/rules/agentops-*.mdc`）即通过。
3. **验证 CLI 往返与无损卸载**：执行 `agentops init --project . --offline --apply`、`agentops doctor --project . --offline` 和 `agentops verify --tool <client> --scope <scope> --project .`，最后执行 `agentops uninstall --tool <client> --scope <scope> --project .`，确认原有的自有规则与自定义技能完整保留。

## 9 大客户端官方契约检查表

| 客户端 | 规范落位（全局 / 项目） | `verify_install.py` 自动检查项 |
| --- | --- | --- |
| **Antigravity** | `~/.gemini/config/plugins/agent-ops-os/` 或 `.agents/plugins/agent-ops-os/` | `plugin.json` 字段白名单与图标、`rules/AGENTS.md` `< 12 KB` 且无 Frontmatter、技能 Frontmatter、链接与脚本 |
| **Claude Code** | `~/.claude/CLAUDE.md`（`@` 导入）+ `CLAUDE.agent-ops-os.md`，或 `CLAUDE.md` + `.claude/skills/` | 唯一托管块、`@~/.claude/CLAUDE.agent-ops-os.md` 目标存在、`< 12 KB`、链接与技能 |
| **OpenAI Codex CLI** | `~/.codex/AGENTS.md` + `skills/`，或 `AGENTS.md` + `.agents/skills/` | 唯一托管块、`< 12 KB`、链接与技能 |
| **Gemini CLI** | `~/.gemini/GEMINI.md` + `skills/`，或 `GEMINI.md` + `.agents/skills/` | 唯一托管块、`< 12 KB`、链接与技能 |
| **Cursor** | `.cursor/rules/agentops-*.mdc` + `.agents/skills/` | `agentops-00-core-os.mdc` 为 `alwaysApply: true` + `description`；其余模块为 `alwaysApply: false` + `description`；全部链接可达 |
| **Windsurf / Copilot / Cline / OpenCode** | `.windsurfrules`、`.github/copilot-instructions.md`、`.clinerules/agent-ops-os.md`、`AGENTS.md` + `.agents/skills/` | 唯一托管块、`< 12 KB`、全部链接可达与技能 |

## CI 流水线覆盖（`.github/workflows/ci.yml`）

每次推送与 PR 均在 **Ubuntu（`ubuntu-latest`）**、**macOS（`macos-latest`）** 与 **Windows（`windows-latest`）** 三系统并行执行：

- `python scripts/validate.py --check-adapters --skip-git-author`（10 重门禁）
- `python -m unittest discover -s tests -v`（`test_agent_ops_os.py` + `test_client_contracts.py`，含破损注入反向断言）
- 基于本地 Git 镜像仓实跑 `install.sh`（Ubuntu & macOS）与 `install.ps1`（Windows）全生命周期：真实 `git clone --depth 1`、全局与项目双范围安装、生成的 `agentops` / `agentops.cmd` 实跑、`update` 幂等更新、无损 `uninstall` 与 `--purge`。
