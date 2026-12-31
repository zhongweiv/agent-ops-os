# CLI 命令参考（`agentops`）

`agentops` 是零第三方依赖的统一 Python 3 入口，全局安装时自动生成 `~/.agent-ops-os/bin/agentops`（macOS/Linux）与 `%USERPROFILE%\.agent-ops-os\bin\agentops.cmd`（Windows）。

## 项目生命周期

| 命令 | 作用 | 常用参数 |
| --- | --- | --- |
| `agentops init` | 初始化新项目（先立总控再建开发） | `--project .`、`--lang en\|zh`、`--preset auto\|minimal\|engineering\|full-ops`、`--with-design`、`--apply` |
| `agentops refactor` | 老项目无损体检与重构（默认只读预览，零删除） | `--project .`、`--lang en\|zh`、`--archive-unmatched`、`--plan-json <file>`、`--apply` |
| `agentops spawn` | 总控唯一调用：查重并增开一条分线 | `--role <role>`、`--feature-name <slug>`、`--model pro\|flash`、`--apply` |
| `agentops doctor` | 1 秒体检：四区隔离、体积、冲突、工单闭环 | `--project .`、`--type auto\|web\|mobile\|desktop\|game\|backend\|cli` |

## 零复制工单总线

| 命令 | 作用 | 常用参数 |
| --- | --- | --- |
| `agentops send` | 创建工单 JSON、动态同步看板、直推唤醒对方 | `--id REQ-A31`（可选）、`--from`、`--to`、`--title`、`--mode plan-only\|commit-push\|deploy\|read-only`、`--body`、`--no-push` |
| `agentops transition` | 推进状态（`AUDITED`/`APPROVED`/`VERIFIED`/`BLOCKED`） | `--id`、`--state`、`--actor`、`--note`、`--no-push` |
| `agentops reply` | 提交 `DONE`/`BLOCKED` 完工回执并通知发起方 | `--id`、`--status DONE\|BLOCKED`、`--sha`、`--tests`、`--summary`、`--no-push` |
| `agentops close` | 复审通过后结项 | `--id`、`--note` |
| `agentops status` | 确定性查询未闭环与超期工单 | `--open-only`、`--stale-hours 24` |

## 自主进化与维护

| 命令 | 作用 | 常用参数 |
| --- | --- | --- |
| `agentops evolve` | 流式扫描本机日志并生成脱敏候选周报 | `--init-profile`、`--profile <path>`、`--dry-run`、`--only-extra`、`--since-days 7`、`--max-mb-per-file 32` |
| `agentops schedule` | 生成本机私有每周定时任务 | `--client antigravity\|windows-task\|macos-launchd\|linux-cron`、`--lang en\|zh`、`--tz Asia/Shanghai`、`--day sun`、`--hour 22`、`--apply`、`--fresh-conversation` |
| `agentops update` | 拉取上游最新基线并无损刷新适配 | `--tool <client\|all>`、`--lang en\|zh`、`--scope global\|project`、`--skip-pull` |
| `agentops uninstall` | 仅移除托管块与白名单技能 | `--tool <client\|all>`、`--scope global\|project`、`--purge` |
| `agentops --version` | 输出当前 CLI 版本 | - |
