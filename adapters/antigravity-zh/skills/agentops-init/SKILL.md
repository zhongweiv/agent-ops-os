---
name: agentops-init
description: >-
  一句话或一条命令完成全品类新项目冷启动（网页/移动 App/桌面/游戏/后端/CLI）与老项目对话/职责无损重构，并提供
  doctor 一键体检。强制先确立总控，其余所有分线一律由总控创建并登记看板。
---

# `agentops-init` · 全品类新项目开局、老项目重构与体检

全品类项目只守一条铁律：**先确立 `【总控】`，其余一切分线对话一律由 `【总控】` 统一创建、查重与登记看板。**

优先使用全局统一 `agentops` 命令（`~/.agent-ops-os/bin/agentops` 或 `agentops.cmd`）；无全局安装时可运行技能自带脚本 `./scripts/bootstrap_project.py`。

完整说明见 [PROJECT_LIFECYCLE.zh-CN.md](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/PROJECT_LIFECYCLE.zh-CN.md)。

## 一、3 档项目预设（默认自动识别类型）

- `minimal`（个人工具 / CLI / 库 / 脚本）：仅启用 `【总控】+【开发】` 双线。
- `engineering`（网页 / 移动 App / 桌面端 / 游戏 / 后端）：双主线 + 按需 `排障 / 基建 / 特性分支`，自动挂载对应类型验收清单。
- `full-ops`（完整商业产品 + 增长）：再按需启用 `运营 / 搜索 / 渠道 / 广告 / 邮箱`。

## 二、先只读判定新项目还是老项目

```sh
agentops refactor --project . --lang zh
```

## 三、新项目开局（`init`）

```sh
agentops init --project . --lang zh --preset auto --with-design
agentops init --project . --lang zh --preset auto --with-design --apply
```

## 四、老项目无损重构（`refactor` · 零永久删除）

1. 先向用户展示只读迁移对照表（老 `AGENTS.md` 绝不覆盖仅末尾无损追加；重复旧对话仅可逆归档，严禁永久删除）。
2. 获用户 1 句确认后带 `--apply` 执行（仅明确同意才追加 `--archive-unmatched`）。
3. 将 `.local/bootstrap-prompts/calibration-*.md` 校准卡片交回对应保留老对话。

## 五、总控增开分线与 `doctor` 一键体检

```sh
agentops spawn --role debug --project . --lang zh --apply
agentops spawn --role feature --feature-name billing-v2 --project . --lang zh --apply
agentops doctor --project .
```

**工作区隔离安全闸**：当目标目录位于系统临时目录或与当前会话工作区无关时，`bootstrap_project.py` 自动退回离线卡片模式，严防测试或脚本误改真实侧栏对话标题；可用 `--offline` 强制离线，或显式传 `--force-live` 解除。

日常跨线自动传票与回执闭环见 [agentops-bus.md](../agentops-bus/SKILL.md).
```

日常跨线自动传票与回执闭环见 [agentops-bus.md](../agentops-bus/SKILL.md)。
