---
name: project-ops-playbook
description: >-
  Universal multi-track collaboration, 12-gate engineering and dual-review
  lifecycle, architecture anti-regression, UI/UX visual acceptance,
  zero-downtime operations, outcome-driven growth/SEO/Ads/community ops, and
  self-evolving rule governance playbook across all projects.
---

# 全局多线协作、12 关交付与自进化工作手册

本手册配套常驻总纲 [core-os.md](../../rules/AGENTS.md)，将长期实战验证的组织架构、双盲互审、工程防回归、视觉验收、零停机上线、结果导向增长与规则自进化机制沉淀为跨项目可复用标准。

## 一、按场景直达对应章节

| 当前任务场景 | 必读参考文件 |
| --- | --- |
| 设新分线、排权责边界、创建项目对话、写跨线票据、维护 `.local/control-tower.md` | [01-multi-track-org-and-control-tower.md](./references/01-multi-track-org-and-control-tower.md) |
| 发起需求、接单必审、双盲互审（A 发起 / B 审核 / 放行）、开发、测试、上线、复盘全流程 | [02-lifecycle-gates-and-dual-review.md](./references/02-lifecycle-gates-and-dual-review.md) |
| 后端/网关/计费/缓存/并发/分页/多渠道/跨模块改动与反回归设计 | [03-architecture-and-anti-regression.md](./references/03-architecture-and-anti-regression.md) |
| 前台页面、交互打磨、原型预览、动效、双主题多视口与零抖动视觉验收 | [04-ui-ux-and-visual-acceptance.md](./references/04-ui-ux-and-visual-acceptance.md) |
| 零停机发版、单份备份、付费实调控制、高危授权、工具路由、标签页与邮件卫生 | [05-deploy-ops-security-and-hygiene.md](./references/05-deploy-ops-security-and-hygiene.md) |
| 增长、SEO/GEO、站外发文、配图、短 UTM、付费广告、社群客服与公告运营 | [06-growth-content-ads-and-community.md](./references/06-growth-content-ads-and-community.md) |
| 判断新规范该写到哪里、防重复建规、规则预算治理、6 步冷启动新项目 | [07-rule-taxonomy-and-evolution.md](./references/07-rule-taxonomy-and-evolution.md) |
| 9 大职能全球一线实战标准、SEO/GEO 严谨验证、四波次飞轮与总控单线复盘 | [08-role-mastery-and-growth-flywheel.md](./references/08-role-mastery-and-growth-flywheel.md) |
| 查历史真实踩坑与已升格规范（每次复盘/收口必查必补） | [evolution-log.md](./references/evolution-log.md) |

## 二、不可跳过的核心主轴（速查）

1. **单一写入权**：一个主仓库与生产环境同一时间仅允许 1 条「开发线」直写与部署；其余业务线只读排查、拟稿、运营与互审。
2. **接单必审与双盲互审闭环**：无论大小交接单，开发线先 `git fetch` 并查真实源码/配置抓暗坑；中高风险或审出隐患严格走 **A 发起 -> B 评审 -> A/总控拍板 -> B 施工自测 -> A/总控独立复审 diff 与实机 -> 放行上线**。
3. **现况与真数据优先**：提及未做项/待拍板前必先实查真态；上线前后都必须实测；构建通过与 HTTP 200 永远不能替代真浏览器肉眼审图。
4. **办完必回执**：承接跨线单完工或遇阻必须主动输出带直达链接的回执代码块并同步看板，未回执不算闭环。
5. **结果负责制与零拖延**：拒绝机械交差；三段简明汇报带时间戳，禁用拖延措辞；权限内低风险高价值项直接做完。

## 三、主动自进化协议（每轮关键收口 + 每周定时挖矿）

1. **触发信号**：用户纠偏或定规、跨对话复现 >=2 次的同类坑点、生产故障根因、平台拒审/风控、工具链兼容性暗坑、规则预算逼近上限。
2. **先查重再归档**：先读 [07-rule-taxonomy-and-evolution.md](./references/07-rule-taxonomy-and-evolution.md) 的四层分流树，查重既有模块与手册；**严禁为同一主题再建第 2 个近义文件**。
3. **追加与升格**：新经验记入 [evolution-log.md](./references/evolution-log.md)（私有项目独有经验记入项目本地 `evolution-local.md`），复现 >=2 次或明确拍板后升格合并并标 `PROMOTED`；每满 15 条做一次精炼合并与体积体检。
