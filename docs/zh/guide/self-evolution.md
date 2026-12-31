# 本地自主进化引擎

每位开发者的沟通习惯、审查严格度与工具偏好都不同。AgentOps OS 内置**纯本地每周自主进化引擎**，无需等待维护者发版即可持续从你自己的历史对话中沉淀规则。

## 双轨隔离（升级永不覆盖）

- **上游公共基线（`~/.agent-ops-os/repo/`）**：执行 `agentops update` 随时同步。
- **个人习惯叠加层（`~/.agent-ops-os/local-rules/`）**：存放 `personal-rules.md`、`evolution-local.md`、`profile.json`，升级与普通卸载均**绝不覆盖或删除**。

## 10 秒启用

```sh
# 1. 安全生成 profile.json、personal-rules.md 与 evolution-local.md
agentops evolve --init-profile

# 2. 只读干跑预览脱敏信号（不改游标、不落盘）
agentops evolve --dry-run

# 3. 输出本周脱敏候选报告至 ~/.agent-ops-os/reports/
agentops evolve
```

## 支持格式与隐私保护

`mine_evolution.py` 全程离线运行，采用按行流式读取 + **32 MB 尾部有界窗口**（多 GB 日志也不会卡顿爆内存），自动过滤初始化模板噪音，并在落盘前将邮箱、URL、用户路径、密钥、IPv4 与自定义正则词打码脱敏。

- **Antigravity**：精准提取 `transcript.jsonl` 中的 `<USER_REQUEST>` 正文。
- **OpenAI Codex CLI**：解析 `~/.codex/sessions/` 嵌套 `payload.role == "user"` 消息。
- **Claude Code**：解析 `~/.claude/projects/` 的 `user` 条目。
- **自定义日志**：在 `~/.agent-ops-os/profile.json` 的 `extra_log_paths` 中追加任意 `.jsonl` 文件或目录。

## 4 平台每周定时任务

```sh
# Antigravity（默认加 --reuse-conversation 复用单条会话，避免侧栏堆积）
agentops schedule --client antigravity --lang zh --tz Asia/Shanghai --day sun --hour 22

# Windows 任务计划程序（加 --apply 立即注册）
agentops schedule --client windows-task --day sun --hour 22

# macOS launchd（加 --apply 立即加载）
agentops schedule --client macos-launchd --day sun --hour 22

# Linux cron（加 --apply 写入用户 crontab）
agentops schedule --client linux-cron --tz Asia/Shanghai --day sun --hour 22
```

!!! note "绝不修改上游仓库"
    本地定时任务只读取本机日志并把草稿写入 `~/.agent-ops-os/local-rules/`，绝不修改或推送任何 Git 仓库。
