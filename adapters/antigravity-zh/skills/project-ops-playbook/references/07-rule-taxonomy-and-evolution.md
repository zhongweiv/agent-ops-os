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

## 二、主动自进化 SOP（双轨：实时记录 + 每周全量日志挖矿）

1. **自动捕获 5 类信号**：用户明确纠偏或拍板「以后都这样」；同类缺陷或返工在不同对话**复现 >=2 次**；线上事故、拒审/风控、缓存污染或回退挖出新根因；工具链或平台政策变化导致旧做法失效；规则体检发现重复文件或 `always_on` 逼近预算上限。
2. **每周跨项目定时挖矿（彻底解决单次触发不精准）**：运行 `python scripts/mine_evolution.py` 增量扫描本机全部项目与 Antigravity / Claude Code / Codex 会话日志，自动打码脱敏并输出候选周报至 `~/.agent-ops-os/reports/`，跨对话复现 `>=2` 次的坑点自动标 `HIGH`。
3. **查重与记录**：动手前查重既有模块与 [evolution-log.md](./evolution-log.md)；私密项目独有规则写入本地 `evolution-local.md`（永不上传开源仓），通用规则记入 `EVO-XXX`。
4. **升格与发版门禁**：复现 >=2 次或明确拍板后升格合并至 Layer A/B/C 并标 `PROMOTED`；同步更新中英文源后运行 `python scripts/build_adapters.py` 与 `python scripts/validate.py --check-adapters`，100% 通过隐私与预算校验后才允许发布新版本。
5. **周期精炼（每满 15 条触发）**：合并重叠条目，确保 `always_on` 总体积严格 `< 16 KB`、零断链、零禁用符号。
6. **文档互联可点击规范**：新建或更新规则、手册、方案或总结 `.md` 文件时，凡引用到同包或本机已存在的其他 `.md` 文件，一律写成可点击链接（跨项目占位模板除外）。

## 三、6 步冷启动一个全新项目

1. **先建置顶双线对话**：按 [01-multi-track-org-and-control-tower.md](./01-multi-track-org-and-control-tower.md) 第五节，起步只创建并置顶 `【总控】全局调度与复审` 与 `【开发】写代码与上线`（绑定项目、6 要素初始提示词）。
2. 复制 `templates/project-AGENTS.md` 为项目根目录 `AGENTS.md`（写清架构边界、分支/发布命令与禁碰红线）。
3. 若涉及前台界面，复制 `templates/project-DESIGN.md` 为 `DESIGN.md`（锁定品牌标识、设计令牌、双主题规范）。
4. 复制 `templates/control-tower.template.md` 为 `.local/control-tower.md`（填入上述双线直达链接与 `REQ-01` 需求表；后续按拆线条件增设其他业务线）。
5. 上线前补齐最小零停机切换脚本 + 单份回滚备份机制 + 核心 CI 守卫单测。
6. 首轮功能完成后按 Gate 10–12 跑通「公网实测 + 真实数据复盘 + 演进日志记录」。
