# 07 · 四层规则分类法、自动进化协议与新项目冷启动

解决「规则越来越多、重复建规、上下文预算爆掉被静默截断、跨项目经验流失」四大长期治理问题。

## 一、四层归属决策树（每次沉淀新规则前必走）

| 层级 | 文件位置 | 加载方式 | 适合放什么 | 容量与硬红线 |
| --- | --- | --- | --- | --- |
| **Layer A · 全局微总纲** | [core-os.md](../../../rules/AGENTS.md) | `always_on`（每轮对话无条件注入） | 跨所有项目、几乎每轮对话都要守的行为公理 | **严控全部 `always_on` 总计 `< 16 KB`**（编译后单文件 `< 12 KB`，确保 **0 条被降级隐藏**） |
| **Layer B · 全局手册技能** | [playbook/SKILL.md](../SKILL.md) | 渐进按需加载 | 跨项目通用的完整流程、12 关检查表、架构/UI/运维/增长细则与演进日志 | 禁止塞入单个项目的 IP、域名、私密表名或业务价格 |
| **Layer C · 专项条件规则** | `core/zh/modules/<single-topic>.md` | `model_decision` + 精确 `description` | 高密度专项规范（深度审查、零停机、付费测试、SEO/GEO、手机排版、生图、浏览器） | **一主题只保留 1 个文件**；命中同主题一律合并进化，严禁新建近义重复文件 |
| **Layer D · 项目级规范** | `<项目根>/AGENTS.md`、`DESIGN.md`、`.local/control-tower.md`、`evolution-local.md` | 仅在该项目目录及其子目录生效 | 本项目独有业务红线、品牌设计、禁用词、定价/路由契约、服务器拓扑、分线花名册 | 不污染其他项目；私人云护栏与密钥永不入公开仓 |

### 一句话判定新需求放哪一层

1. 只和**当前某个项目**有关（品牌词、域名、服务器、业务策略） -> **Layer D**。
2. 跨项目通用、且**只在特定场景才用**的长细则 -> **Layer C**（合并进既有同主题模块）。
3. 跨项目通用的**协作流程、评审关卡、检查清单与脱敏经验** -> **Layer B**（`playbook/references/` 或 [evolution-log.md](./evolution-log.md)）。
4. 跨项目、**几乎每轮对话都必须遵守的 1 句话行为铁律** -> **Layer A**（合入 [core-os.md](../../../rules/AGENTS.md)，确认总 `always_on < 16 KB`）。

## 一点五、四区规范目录物理隔离与防打架优先级契约

| 分区 | 规范目录 | 维护主体 | 是否入 Git | 裁决优先级 |
| --- | --- | --- | --- | --- |
| **Zone 1 · 全局上游 OS** | `~/.agent-ops-os/repo/`（编译至各端插件/托管块） | 上游 `AgentOps OS` | 否（本机） | **1（基线）** 通用工程公理与安全底线 |
| **Zone 2 · 个人全局习惯层** | `~/.agent-ops-os/local-rules/`（`personal-rules.md`、`evolution-local.md`、`profile.json`） | 开发者个人 | 否（本机） | **2** 覆盖 Zone 1 的风格/沟通/偏好 |
| **Zone 3 · 项目团队自定义规范** | `<project>/.agentops/rules/`（`project-rules.md` 等）+ 薄索引 `<project>/AGENTS.md` + `DESIGN.md` | 项目团队共享 | **是** | **3** 覆盖 Zone 1/2 的技术栈、命名与部署规则 |
| **Zone 4 · 项目本机私有态** | `<project>/.local/`（`control-tower.md`、`bus/`、`evolution-local.md`、`overrides.md`） | 本机私有 | **严禁入库**（`.gitignore`） | **4（最高本地态）** 本地别名/看板/工单 |

三条防冲突铁律：
1. **物理分目录**：上游 `update` 只刷新 Zone 1 与托管块；`<project>/AGENTS.md` 保持薄索引指向 `.agentops/rules/`，**严禁把全局总纲正文整段复制进项目 `AGENTS.md`**。
2. **明确裁决顺序 + 锁定安全底线**：`Zone 4 > Zone 3 > Zone 2 > Zone 1`；但零密钥泄露、删资源/付费/外发必确认、对话可逆归档禁误删等安全底线在任何更高分区均**不可降级**。
3. **自动冲突体检**：随时跑 `python ./scripts/bootstrap_project.py doctor --project .`，自动拦截 `.local/` 误入库、`AGENTS.md` 复制膨胀与跨区互斥指令冲突。

## 二、双轨主动自进化 SOP（公共基线 + 个人习惯叠加层）

1. **自动捕获 5 类信号**：用户明确纠偏或拍板「以后都这样」；同类缺陷或返工在不同对话**复现 >=2 次**；线上事故、拒审/风控、缓存污染或回退挖出新根因；工具链或平台政策变化导致旧做法失效；规则体检发现重复文件或 `always_on` 逼近预算上限。
2. **初始化个人自主进化档案**：运行 `python scripts/mine_evolution.py --init-profile`，非破坏性生成 `~/.agent-ops-os/profile.json`、`local-rules/personal-rules.md` 与 `local-rules/evolution-local.md`。用户可自由扩展 `custom_signal_patterns`、`custom_redactions` 与 `extra_log_paths`，彻底不依赖维护者更新。
3. **每周跨项目定时挖矿**：运行 `python scripts/mine_evolution.py`（或通过 `python scripts/setup_evolution.py --client antigravity|windows-task|macos-launchd|linux-cron` 生成纯本地每周任务），增量扫描本机 Antigravity / Claude Code / Codex 会话日志并自动打码输出至 `~/.agent-ops-os/reports/`，跨对话复现 `>=2` 次自动标 `HIGH` 并生成个人叠加层草稿。详见 [用户自主进化引擎指南](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/SELF_EVOLUTION.zh-CN.md)。
4. **查重与双轨隔离**：个人习惯与私有项目经验一律写入 `~/.agent-ops-os/local-rules/`（上游 `update` 永不覆盖），跨项目通用经验才记入 [evolution-log.md](./evolution-log.md) 的 `EVO-XXX`。
5. **升格与发版门禁**：通用规则复现 >=2 次或明确拍板后合并至 Layer A/B/C 并标 `PROMOTED`；同步更新中英文源后运行 `python scripts/build_adapters.py` 与 `python scripts/validate.py --check-adapters`，100% 通过隐私与预算校验后才允许发布。
6. **周期精炼（每满 15 条触发）**：合并重叠条目，确保 `always_on` 总体积严格 `< 16 KB`、零断链、零禁用符号。
7. **文档互联可点击规范**：新建或更新规则、手册、方案或总结 `.md` 文件时，凡引用到同包或本机已存在的其他 `.md` 文件，一律写成可点击链接（跨项目占位模板除外）。

## 三、6 步冷启动新项目 / 重构老项目

1. **统一入口 `agentops-init`（`bootstrap_project.py`）**：按 [01-multi-track-org-and-control-tower.md](./01-multi-track-org-and-control-tower.md) 第五节与 [agentops-init.md](../../agentops-init/SKILL.md)，新项目跑 `init`（先确立并置顶 `【总控】`，再由总控创建并置顶 `【开发】`）；老项目跑 `refactor`（先出只读体检对照表，确认后无损追加 + 可逆归档 + 校准老对话）。
2. 确认 `<项目根>/AGENTS.md` 已就位（新项目从 `templates/project-AGENTS.md` 创建，老项目仅末尾无损追加治理段）。
3. 涉及前台界面时加 `--with-design` 生成 `DESIGN.md`（锁定品牌标识、设计令牌与双主题规范）。
4. 确认 `.gitignore` 已忽略 `.local/`，且 `.local/control-tower.md` 已写入双主线直达链接与 `REQ-01`。
5. 上线前补齐最小零停机切换脚本 + 单份回滚备份机制 + 核心 CI 守卫单测。
6. 首轮功能完成后按 Gate 10–12 跑通「公网实测 + 真实数据复盘 + `.local/evolution-local.md` 沉淀」。
