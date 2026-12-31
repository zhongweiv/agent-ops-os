# 架构设计、10 重 CI 门禁与双系统测试

AgentOps OS 以一套中英 1:1 双语源目录（`core/en/` 与 `core/zh/`）编译适配 9 大客户端，由自动化门禁与跨平台测试共同守住隐私、体积、链接与行为正确性。

## 单源编译管线

- `core/en/` 与 `core/zh/`：严格 1:1 对齐的 `core-os.md`、7 章 `playbook/` + `evolution-log.md`（`EVO-001` 至 `EVO-034`）以及 15 份专项 `modules/`。
- `scripts/build_adapters.py`：按目标客户端目录重写相对链接，将 `bootstrap_project.py` 与 `ticket_bus.py` 自包含打入 `skills/*/scripts/`，确保常驻核心 `< 12,000 B`。
- `scripts/agentops.py`：统一命令入口，由 `scripts/install_helper.py` 自动写入 `~/.agent-ops-os/bin/`。

## 10 重自动校验门禁（`scripts/validate.py --check-adapters`）

1. **隐私零泄露**：拦截私有词、非示例邮箱、真实用户路径、密钥及公网 IPv4（公开来源署名白名单仅限 README 与 CHANGELOG）。
2. **相对链接与图片**：校验全部相对 Markdown 链接与 HTML `<img>` 路径存在且无硬编码 `file:///`。
3. **双语 1:1 对齐**：校验 `core/en/` 与 `core/zh/` 文件集合完全一致。
4. **常驻上下文预算**：所有编译后的常驻核心文件严格 `< 12,000 B`。
5. **插件 Schema 校验**：校验 Antigravity `plugin.json` 字段白名单、图标与建议提示词数量上限。
6. **符号与措辞卫生**：拦截 Unicode 箭头与地域中心禁用词。
7. **Git 提交作者校验**：要求本地仓使用 GitHub noreply 公开身份。
8. **主图与双语文档成对**：校验 `1280x640` `hero-banner.png`、`architecture-overview.png` 与全部双语文档成对存在。
9. **脚本语法与模块防撞**：对全部源码与内嵌脚本跑 `py_compile` 并拦截重名模块。
10. **适配产物零漂移**：临时目录重编后逐字节比对 `adapters/`。

## 双系统行为测试套件（`tests/test_agent_ops_os.py`）

CI 在 `ubuntu-latest` 与 `windows-latest` 双矩阵自动运行，验证：

- 统一 `agentops` CLI 版本与全子命令分发。
- 6 类项目及多仓嵌套 Git 工作区识别与预设匹配。
- 真实本地 HTTP `ConversationService` 桩验证 `init` / `refactor` / `spawn`（断言 `DeleteConversation` 调用为 `0`）。
- `doctor` 检出 `.local/` 误入 Git、`AGENTS.md` 膨胀、跨区冲突、安全降级与未结单。
- `ticket_bus.py` 状态机、UTF-8 原生直推、`REQ-A31` 自定义 ID 与 5 列看板语义隔离更新。
- 9 端安装、幂等升级、无损卸载、`--purge` 及隔离环境 `agentops(.cmd)` 启动器实跑。
- 流式日志挖掘器覆盖 Antigravity / Codex / Claude 格式、模板过滤与自定义脱敏。
- 4 平台定时生成及默认 `--reuse-conversation`。
