# 架构设计、10 重 CI 门禁与双系统测试

AgentOps OS 以一套中英 1:1 双语源目录（`core/en/` 与 `core/zh/`）编译适配 9 大客户端，由自动化门禁与跨平台测试共同守住隐私、体积、链接与行为正确性。

## 单源编译管线

- `core/en/` 与 `core/zh/`：严格 1:1 对齐的 `core-os.md`、7 章 `playbook/` + `evolution-log.md`（`EVO-001` 至 `EVO-037`）以及 15 份专项 `modules/`。
- `scripts/build_adapters.py`：按目标客户端真实落位重写相对链接（含 Cursor 与 Universal 的 `.agents/skills/`），将 `bootstrap_project.py` 与 `ticket_bus.py` 自包含打入 `skills/*/scripts/`，确保常驻核心 `< 12,000 B`。
- `scripts/agentops.py`：统一命令入口，由 `scripts/install_helper.py` 自动写入 `~/.agent-ops-os/bin/`（`verify` 子命令直调 `scripts/verify_install.py`）。

## 10 重自动校验门禁（`scripts/validate.py --check-adapters --run-tests`）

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

## 三系统行为、契约与真实安装器测试套件

CI 在 `ubuntu-latest`、`macos-latest` 与 `windows-latest` 三系统并行运行：

- `tests/test_agent_ops_os.py`：覆盖 `agentops` CLI 分发（含 `verify`）、6 类项目与多仓嵌套 Git 识别、本地 HTTP `ConversationService` 桩（零 `DeleteConversation`）、`doctor` 冲突检测、`ticket_bus.py` 状态机与 UTF-8 原生直推及 5 列看板同步、9 端安装/卸载/`--purge`、流式挖掘器及 4 平台调度生成（默认按周，支持可选 `--day daily`）。
- `tests/test_client_contracts.py`：覆盖全部 9 个客户端在 `global` / `project` 双范围、`en` / `zh` 双语言下的安装、幂等重装、`verify_install.py` 反向故障拦截（缺 `alwaysApply`、断链、重复标记）及无损卸载保留用户规则、技能与 Cursor `.mdc`。
- **真实 Shell / PowerShell 安装器端到端冒烟**：在隔离临时目录基于本地 Git 镜像实跑 `sh install.sh`（Ubuntu & macOS）与 `pwsh ./install.ps1`（Windows），验证生成的 `agentops` / `agentops.cmd` 全链路、`update`、无损 `uninstall` 与 `--purge`。

关于真实运行时实测与三层验证边界，详见 [测试与验证矩阵](./testing.md)。
