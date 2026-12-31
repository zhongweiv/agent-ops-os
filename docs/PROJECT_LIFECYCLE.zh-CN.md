# 项目生命周期规范：新项目开局与老项目重构

[English](./PROJECT_LIFECYCLE.md) | [简体中文](./PROJECT_LIFECYCLE.zh-CN.md)

AgentOps OS 只用一条核心纪律解决「多人/多项目上手乱开对话」的问题：

> **先立 `【总控】`，其余一切分线对话一律由 `【总控】` 统一创建、查重与登记看板。**

## 1. 生命周期全景图

```mermaid
flowchart TD
    A["打开任意项目"] --> B{"新项目还是老项目？"}
    B -->|"新项目 / 空目录"| C["bootstrap_project.py init"]
    C --> D["升级当前对话并置顶为【总控】"]
    D --> E["总控自动创建并置顶【开发】（6 要素开场）"]
    E --> F["生成 AGENTS.md / .gitignore(.local/) / control-tower.md"]

    B -->|"已有代码 / 多条历史对话"| G["bootstrap_project.py refactor（只读体检表）"]
    G --> H{"你确认迁移表？"}
    H -->|"确认"| I["无损追加 AGENTS.md + 改名置顶 + 可逆归档重复线"]
    I --> J["输出保留老对话的角色校准提示词卡片"]

    F --> K["后续仅由【总控】按需增开专职/特性分线 (spawn)"]
    J --> K
```

## 2. 一句话触发（最推荐）

装好 AgentOps OS 后，只需在任意项目打开第 1 个对话直接说：

- **新项目开局**：`按 AgentOps OS 初始化这个项目，把当前对话设为总控并创建开发线`
- **老项目重构**：`按 AgentOps OS 体检并重构这个老项目的对话和职责，先给我看方案，不要删对话`
- **总控增开分线**：`帮我新开一条【排障】分线并登记进总控看板`

触发 `agentops-init` 技能后，Agent 会自动调用 `scripts/bootstrap_project.py` 执行标准化编排（老项目默认先出只读体检对照表）。

## 3. 直接命令行调用

### 新项目一键初始化

```sh
# 预览模式（零写入）
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang zh --with-design

# 正式执行：补齐治理文件 + 置顶总控 + 创建置顶开发线 + 写看板
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang zh --with-design --apply
```

### 老项目无损体检与重构（零永久删除）

```sh
# 第一步：纯只读盘点全部现有规则文件与活跃对话，输出迁移对照表
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang zh

# 第二步：核对确认后正式执行（仅明确同意时才追加 --archive-unmatched）
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang zh --apply
```

`refactor --apply` 严格守住 4 条安全底线：
- **绝不覆盖已有 `AGENTS.md`**：缺少多线治理段时仅在末尾无损追加。
- **代码层永久禁用 `DeleteConversation`**：重复或经批准归档的旧对话一律走可逆归档。
- **不断历史上下文**：自动生成 `.local/bootstrap-prompts/calibration-*.md`，贴回保留的老对话即可无缝校准新权责。
- **自动刷新 `.local/control-tower.md`**：写入全部活跃分线的真实 `conversation://` 直达链接。

### 总控按需增开新分线

```sh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role debug --project . --lang zh --apply
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role feature --feature-name billing-v2 --project . --lang zh --apply
```

同一职责唯一权分线重复创建会被自动拦截（`feature` 按 `--feature-name` 独立去重）。

## 4. 6 大客户端兼容说明

- **Antigravity**：原生对接本地 `ConversationService`，一键完成查重、改名、置顶、可逆归档、新建带 6 要素初始提示词的对话及看板链接登记。
- **Claude Code / OpenAI Codex CLI / Cursor / Gemini CLI / Windsurf / Copilot / Cline / OpenCode**：自动落盘相同项目治理文件，并在 `.local/bootstrap-prompts/` 输出即拿即贴的开场与角色校准卡片。
