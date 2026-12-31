---
name: agentops-init
description: >-
  一句话或一条命令完成新项目冷启动与老项目对话/职责无损重构。强制先确立总控，其余所有分线一律由总控创建并登记看板。触发场景：用户输入
  "/agentops-init"、"按 AgentOps OS 初始化这个项目"、"重构这个老项目的对话和职责"、或由总控"帮我开一条排障/运营/特性分线"。
---

# `agentops-init` · 新项目冷启动与老项目无损重构技能

全项目只守一条铁律：**先确立 `【总控】`，其余一切分线对话一律由 `【总控】` 统一创建、查重与建册。**

完整说明见 [PROJECT_LIFECYCLE.zh-CN.md](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/PROJECT_LIFECYCLE.zh-CN.md)。

## 一、第一步：先只读判断新项目还是老项目

动手改任何文件或对话前，先跑只读体检：

```sh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang zh
```

- **全新项目**（无 `AGENTS.md`、无 `.local/control-tower.md`、仅 0–1 个对话）：转走 `init`。
- **老项目**（已有代码/规则或多条历史对话）：留在 `refactor`。

## 二、新项目开局（`init`）

1. 先预览（零写入）：
   ```sh
   python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang zh --with-design
   ```
2. 确认后执行：
   ```sh
   python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang zh --with-design --apply
   ```
   - 自动给 `.gitignore` 追加 `.local/`，生成 `AGENTS.md`、可选 `DESIGN.md`、`.local/control-tower.md` 与 `.local/evolution-local.md`。
   - 在 Antigravity 中：将当前对话升级置顶为 `【总控】全局调度与复审`，由总控自动创建并置顶 `【开发】写代码与上线`（附完整 6 要素开场提示词），并将两条真实 `conversation://` 直达链接写入看板。
   - 在 Claude Code / Codex / Cursor / Gemini CLI / Universal 中：自动在 `.local/bootstrap-prompts/` 生成可复制开场卡片。

## 三、老项目重构（`refactor` · 零永久删除）

1. 必须先向用户展示只读迁移对照表：
   - 现有 `AGENTS.md` **绝不覆盖**，仅在缺少多线治理章节时于末尾无损追加；
   - 列出每条现有对话的计划动作（晋升总控 / 改名并校准职责 / 置顶或取消置顶 / 保留待审 / **可逆归档重复线**）；
   - 若缺失 `【总控】` 或 `【开发】`，明示将由总控补建。
2. **获用户 1 句确认后**才带 `--apply` 执行（仅在用户明确同意时才追加 `--archive-unmatched`；严禁永久删除任何老对话）：
   ```sh
   python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang zh --apply
   ```
3. 结束后把 `.local/bootstrap-prompts/calibration-*.md` 中的「角色校准提示词」作为独立代码块交给用户贴回对应保留老对话，既保留历史上下文又无缝接轨新职责边界。

## 四、总控按需增开专职分线（仅总控可调）

仅在命中拆线条件时增开 `debug`、`ops`、`seo`、`dist`、`ads`、`mail`、`infra` 或独立分支 `feature`：

```sh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role debug --project . --lang zh --apply
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role feature --feature-name billing-v2 --project . --lang zh --apply
```

后续跨线交接票据与回执格式严格遵守 [copyable-prompts-codeblock.md](../copyable-prompts-codeblock/SKILL.md)。
