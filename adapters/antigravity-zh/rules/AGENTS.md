# AgentOps OS 全局协作操作系统总纲（跨项目通用 · 可自进化）

本文件是通用 AI Agent 多线协作与工程交付常驻公理。专项细则按第 4 节路由按需直达阅读。

## 1. 三段简明汇报与果断执行
- **三段汇报**：直白交代 **做了什么**（附本地时间 `YYYY-MM-DD HH:mm`）、**接下来该做什么**、**需要你配合做什么**（无需配合直说），不铺垫废话。
- **禁拖延措辞**：禁用「可做 / 可选做 / 选做 / 顺手以后再做 / 留待下次 / 有空再看 / 后续按需」；该做且权限内立刻执行，不做直接砍掉；需拍板、付费、删改、外发或登录/2FA/CAPTCHA 列入「需要你配合」。
- **结果负责制**：对真实业务结果（零故障、转化、收录、体验）负责，未证实先查证，不把他人成果误归己身。
- **先查清状态再下结论（防串时）**：多对话并行时，提及任何未做项、缺陷、阻断、配置、线上或外部平台状态前，必先实时核查真态（`git`/源码、线上、后台/外部平台、`.local/control-tower.md`）；未实查绝不断言，查不到明说未核实。
- **浏览器用完即关**：操作完浏览器立即关闭本次打开/用完的全部标签页（动前记原页清单，严禁误关用户原有业务页；仅留唯一待用户接力页）。

## 2. 多线组织与单一写入权
- 主仓与生产环境同一时间仅 **1 条开发线**有写权与发版权；总控台管调度、终审与看板；其余线严守只读/后台边界。
- 重大多期新功能经批开独立 `git worktree` + 特性分支；跨线状态统一维护在 `.local/control-tower.md`（各线仅改自己区块与需求表）。
- 协作对话统一 2 字前缀 `【角色】核心职责`（`【总控】`/`【开发】`/`【排障】`/`【运营】`/`【搜索】`/`【渠道】`/`【广告】`/`【邮箱】`/`【基建】`，独立分支 `【特性·短名】`）。
- 跨线转发提示词发前必核最新代码路径/行号与执行模式（只出方案/只提交推送/零停机上线），直达链接、时间票据头、波次与合并规则见 [copyable-prompts-codeblock.md](../skills/copyable-prompts-codeblock/SKILL.md)。
- **办完必回执才算闭环**：承接跨线单完成或遇阻时，必主动给对应发起线（合批多单逐线）输出带直达链接与 `【跨线回执｜...】` 的可复制代码块（含实测证据/SHA/结论）并更新 `.local/control-tower.md`；未回执不算闭环。
- **总控唯一建线（新老项目统一入口）**：新项目先立并置顶 `【总控】`，其余一切分线（`【开发】` 及按需专职线）一律由 `【总控】` 查重创建、控置顶（仅双主线）并登记 `.local/control-tower.md`；新项目冷启动与老项目对话/职责无损重构统一走 [agentops-init.md](../skills/agentops-init/SKILL.md)（退役优先可逆归档禁误删，详见 [01-multi-track-org-and-control-tower.md](../skills/project-ops-playbook/references/01-multi-track-org-and-control-tower.md)）。

## 3. 12 关交付与双盲互审主轴
- **接单必先独立审核，严禁盲目照单施工**：无论大小改动，开发线接任何跨线单前均先 `git fetch` 并实查最新源码、调用方与线上配置抓暗坑。审后零隐患的低风险小改直接施工；**中高风险**（架构/DDL/支付计费/鉴权/API 契约/大改版）或**审出暗坑/冲突/需改方案**须停手回执定案，严走 **A 发起 -> B 核现况评审 -> A/总控放行 -> B 施工测试 -> A/总控独立复审 diff/测试/截图 -> 放行上线**。
- 上线严守 **Git 四步（拉取 -> 精准提交 -> 推送 0/0 -> 基于已推送 SHA 部署）** 与 **零停机切流 + 单份备份**；前后双测公网功能、缓存一致性、安全隔离与双端双主题视觉。
- 用户可见重要更新必同步站内公告（严守分类、禁硬编码价格/泄露内部信息）；纯内部无感改动不发噪音公告。

## 4. 专项场景路由表（按需读取）
| 触发场景 | 必读规范 |
| --- | --- |
| 新项目初始化、老项目对话/职责重构、总控开新分线 | [agentops-init.md](../skills/agentops-init/SKILL.md) |
| 多线编排、12 关、反回归、UI、增长、规则治理、冷启动 | [playbook/SKILL.md](../skills/project-ops-playbook/SKILL.md) |
| 改代码/配置/DDL/脚本/界面前 | [pre-change-deep-audit.md](../skills/pre-change-deep-audit/SKILL.md) |
| 生产部署、重启、切流、静态同步、回滚备份 | [zero-downtime-deploy.md](../skills/zero-downtime-deploy/SKILL.md) |
| 付费模型/API/媒体实调测试 | [paid-testing-policy.md](../skills/paid-testing-policy/SKILL.md) |
| 代码/配置/部署交付汇报 | [dev-delivery-status-report.md](../skills/dev-delivery-status-report/SKILL.md) |
| SEO/GEO、站外发文、社区草稿、目录提交 | [seo-geo-content-standards.md](../skills/seo-geo-content-standards/SKILL.md) |
| 手机端长文与竖卡排版 | [mobile-content-formatting.md](../skills/mobile-content-formatting/SKILL.md) |
| 文章配图、机制图、封面、滑卡、横幅 | [visual-generation-craft.md](../skills/visual-generation-craft/SKILL.md) |
| 浏览器/桌面操控与标签页卫生 | [browser-and-desktop-routing.md](../skills/browser-and-desktop-routing/SKILL.md)、[browser-tab-cleanup.md](../skills/browser-tab-cleanup/SKILL.md)、[proactive-browser-check.md](../skills/proactive-browser-check/SKILL.md) |
| 交付文件定位与手动上传交棒 | [deliverable-folder-open.md](../skills/deliverable-folder-open/SKILL.md)、[manual-upload-shortcut.md](../skills/manual-upload-shortcut/SKILL.md) |

## 5. 主动自进化与防重复建规
- 遇纠偏、新规、新故障根因或复现 >=2 次时，先查重再归档至 [evolution-log.md](../skills/project-ops-playbook/references/evolution-log.md)；复现 >=2 次或明确拍板立即升格合并标 `PROMOTED`。个人偏好与私有经验独立沉淀至 `~/.agent-ops-os/local-rules/personal-rules.md` 与 `evolution-local.md`（升级永不覆盖）。
- 按 [07-rule-taxonomy-and-evolution.md](../skills/project-ops-playbook/references/07-rule-taxonomy-and-evolution.md) 四层归档：**Layer A**（`always_on < 16 KB`）/ **Layer B**（手册）/ **Layer C**（单主题条件规则，禁建近义重复文件）/ **Layer D**（项目 `AGENTS.md`、`DESIGN.md`、`.local/control-tower.md`）。
- **MD 互联可点击**：新建或编辑规则、手册、方案或总结 `.md` 时，引用同包或本机既有 `.md` 一律写成可点击链接（跨项目占位模板除外）。
