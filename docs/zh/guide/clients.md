# 9 大客户端适配、生效范围与无损卸载

一份双语单源通过幂等托管块（`<!-- agent-ops-os:start --> ... <!-- agent-ops-os:end -->`）写入 9 大工具，绝不覆盖你原有的任何规则。

## 客户端矩阵

| 客户端 | 接线方式 | 自包含独立脚本 |
| --- | --- | --- |
| **Antigravity** | 原生插件（`adapters/antigravity-zh/`、`adapters/antigravity/`） | 已内置 |
| **Claude Code** | `skills/` + `CLAUDE.agent-ops-os.md` + `CLAUDE.md` 托管 `@` 导入 | 已内置 |
| **OpenAI Codex CLI** | `skills/` + `AGENTS.md` 托管块 | 已内置 |
| **Cursor** | 防冲突前缀 `.cursor/rules/agentops-*.mdc` + `.agents/skills/` | 已内置 |
| **Gemini CLI** | `skills/` + `GEMINI.md` 托管块 | 已内置 |
| **Windsurf** | `.windsurfrules` 托管块 + `.agents/skills/` | 已内置 |
| **GitHub Copilot** | `.github/copilot-instructions.md` 托管块 | 已内置 |
| **Cline** | 独立 `.clinerules/agent-ops-os.md` | 已内置 |
| **OpenCode** | `AGENTS.md` 托管块 + `.agents/skills/` | 已内置 |

## 默认生效范围与随时关闭

- **默认全局生效吗？** 是（默认 `--scope global`）。
- **单项目试用**：传 `--scope project`，仅在当前仓生效，完全不影响其他项目。
- **临时关闭（Antigravity）**：在 Customizations / Plugins 页一键开关 `AgentOps OS`（`customization://agent-ops-os`），无需重启。

## 无损升级与一键卸载

```sh
# 拉取最新基线并刷新托管块（绝不碰你自己的规则）
agentops update --tool antigravity --lang zh

# 仅剥离 AgentOps OS 托管块、白名单技能与 agentops-*.mdc
agentops uninstall --tool all

# 彻底清空（一并删除 ~/.agent-ops-os/local-rules、profile.json、报告与 bin 启动器）
agentops uninstall --tool all --purge
```

卸载后你在 `CLAUDE.md` / `AGENTS.md` / `GEMINI.md` 中的自有正文、自定义技能以及非 `agentops-` 前缀的 Cursor `.mdc` 文件均 **100% 原样保留**。
