# 高频口令与 5 条高杠杆实战习惯

## 直接复制即用的 6 条口令

| 场景 | 一句话发给对话 |
| --- | --- |
| 新项目开局 | `按 AgentOps OS 初始化这个项目：置顶当前对话为总控，自动识别类型并创建开发线。` |
| 老项目无损整理 | `先只读运行 agentops refactor 给我看迁移表，绝不覆盖 AGENTS.md，也不删任何老对话。` |
| 派发中高风险改动 | `用 agentops send 给开发发一张 plan-only 工单处理 <目标>，先核实时源码与调用方。` |
| 查未闭环与规则冲突 | `运行 agentops status --open-only 和 agentops doctor，列出所有未结单和冲突。` |
| 拍板推翻重构 | `重构方案已拍板：彻底删除废弃死码（Git 留史），一次扫清全部调用方。` |
| 沉淀个人习惯 | `把这条偏好写入 ~/.agent-ops-os/local-rules/personal-rules.md（团队共守则写 .agentops/rules/project-rules.md）并跑一次 agentops doctor。` |

## 5 条真正省心的高杠杆习惯

1. **起步只开 2 条线，别第 1 天建 9 个空会话。** 只置顶 `【总控】` + `【开发】`；等真的有每日例行巡检或长期独立特性时再由总控 `spawn` 拆线。
2. **按风险配流程重量。** 无副作用小改查清代码后直改；计费、鉴权、DDL、接口契约必先 `plan-only` 双盲互审；多天大功能另开 `git worktree`。
3. **`AGENTS.md` 保持薄索引，按角色选模型。** 细则下沉 `.agentops/rules/` 与按需技能（常驻 `< 12 KB`）。总控与开发用 `pro`，高频巡检用 `flash`。
4. **不要把构建通过当验收完成。** 改 UI 必看真实多端双主题截图；改共享后端接口必附各消费端 1:1 契约核对清单。
5. **保持每周自进化清爽。** 先用 `agentops evolve --dry-run` 预览信号再改 `profile.json`；定时任务保持默认 `--reuse-conversation` 复用单条会话。
