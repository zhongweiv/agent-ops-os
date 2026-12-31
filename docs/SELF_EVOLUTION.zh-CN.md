# 用户自主进化引擎指南

[English](./SELF_EVOLUTION.md) | [简体中文](./SELF_EVOLUTION.zh-CN.md)

每位开发者的沟通偏好、代码审校习惯与工具链各不相同。AgentOps OS 内置了一套**完全不依赖维护者上游更新**的本地每周自主进化引擎，让你基于自己的多项目历史对话持续沉淀专属规则。

## 1. 双轨隔离架构（升级永不覆盖）

系统把规则严格拆成两条互不干扰的轨道：

- **上游公共基线**（`~/.agent-ops-os/repo/`）：通用的协作公理、12 关双盲互审、零停机发布与脱敏实战经验，随时通过 `install.sh update` 或 `install.ps1 -Action update` 同步。
- **个人习惯叠加层**（`~/.agent-ops-os/local-rules/`）：
  - `personal-rules.md`：记录你的汇报偏好、审校严格度、测试顺序与常用工具边界。
  - `evolution-local.md`：记录仅属于你本机或私有项目的避坑经验，绝不混入公开仓。
  - `~/.agent-ops-os/profile.json`：定义你自己的正则挖掘规则、额外日志目录、触发阈值与私有脱敏词表。

执行任何 `update` 操作都**不会覆盖** `profile.json`、`personal-rules.md` 与 `evolution-local.md`。

## 2. 10 秒初始化与试跑

一键生成个人配置与叠加层模板（已存在文件自动跳过）：

```sh
python scripts/mine_evolution.py --init-profile
```

先只读干跑预览命中的脱敏信号（不改游标、不写文件）：

```sh
python scripts/mine_evolution.py --dry-run
```

正式生成第一份私有候选周报至 `~/.agent-ops-os/reports/`：

```sh
python scripts/mine_evolution.py
```

## 3. 自定义 `~/.agent-ops-os/profile.json`

参考 [`templates/evolution-profile.example.json`](../templates/evolution-profile.example.json) 按个人习惯调整：

- `since_days`：首次扫描回溯天数（后续自动按字节游标增量扫描）。
- `min_distinct_conversations`：跨多少个独立对话复现才标记为 `HIGH`（默认 `2`）。
- `include_builtin_patterns`：设为 `false` 可仅保留你自定义的信号规则。
- `extra_log_paths`：追加其他自建 Agent 工具的 `.jsonl` 日志文件或目录。
- `custom_signal_patterns`：添加个人习惯正则（如命名风格、常用框架偏好、厌恶的冗长表述）。
- `custom_redactions`：追加内部项目代号、私有域名等脱敏规则，落盘前自动打码。

## 4. 一键配置 4 端每周定时自进化

`scripts/setup_evolution.py` 仅生成针对 `~/.agent-ops-os/local-rules/` 的本地定时任务，**绝不会修改或推送任何上游 Git 仓库**。

```sh
# Antigravity（新建自动化默认禁用，生成后请在 Automations 面板手动开启）
python scripts/setup_evolution.py --client antigravity --lang zh --tz Asia/Shanghai --day sun --hour 22

# Windows 任务计划程序（生成脚本并打印 schtasks 命令；加 --apply 立即注册）
python scripts/setup_evolution.py --client windows-task --day sun --hour 22

# macOS launchd（生成 plist 至 ~/Library/LaunchAgents/；加 --apply 立即加载）
python scripts/setup_evolution.py --client macos-launchd --day sun --hour 22

# Linux cron（生成 .cron 文件；加 --apply 写入用户 crontab）
python scripts/setup_evolution.py --client linux-cron --tz Asia/Shanghai --day sun --hour 22
```

也可在安装时直接加上 `--with-evolution`（macOS/Linux）或 `-WithEvolution`（Windows）。

## 5. 各客户端如何加载 `personal-rules.md`

| 客户端 | 推荐接入方式 |
| --- | --- |
| **Antigravity** | 将精炼后的核心习惯写入 `~/.gemini/config/rules/`（注意全部 `always_on` 总计 `< 16 KB`）。 |
| **Claude Code** | 在个人 `~/.claude/CLAUDE.md` 中引入 `@~/.agent-ops-os/local-rules/personal-rules.md`。 |
| **OpenAI Codex CLI** | 在 `~/.codex/AGENTS.md` 中引用 `~/.agent-ops-os/local-rules/personal-rules.md`。 |
| **Cursor** | 将审校后的个人规则同步至 `.cursor/rules/99-personal.mdc`（`alwaysApply: true`）。 |
| **Gemini CLI** | 在 `~/.gemini/GEMINI.md` 中引用 `~/.agent-ops-os/local-rules/personal-rules.md`。 |
| **Universal（Windsurf / Copilot / Cline / OpenCode）** | 在本地规则文件追加精炼条目（私有内容务必加入 `.gitignore`）。 |

## 6. 向上游贡献通用经验（非必选）

若你在 `evolution-local.md` 中沉淀了跨项目普遍适用的规则，彻底去除私有名称、路径与密钥后，欢迎按 [`CONTRIBUTING.md`](../CONTRIBUTING.md) 提交 PR，并通过 `python scripts/validate.py --check-adapters` 全门禁校验。
