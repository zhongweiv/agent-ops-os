# 演进日志（Evolution Log · 脱敏通用基线）

记录跨项目实战中提炼的通用踩坑、纠偏与规则升格历史。项目私有经验请写入各自项目本地的 `evolution-local.md`（升级插件时永不覆盖）。

| 编号 | 类别 | 现象与根因（脱敏通用化） | 可执行改进规则 | 升格目标 | 状态 |
| --- | --- | --- | --- | --- | --- |
| `EVO-001` | 规则治理 | 同一汇报要求被重复建成 3 个规则文件且漏写 `trigger:`，导致常驻层膨胀超预算被静默隐藏 | 建立四层分类法、合并重复文件、专项重规则改为按需触发、写入前强制查重并控 `always_on < 16 KB` | [core-os.md](../../../rules/AGENTS.md) + [07](./07-rule-taxonomy-and-evolution.md) | `PROMOTED` |
| `EVO-002` | 视觉防抖 | 异步接口返回后才把顶部横幅插入文档流，每次刷新砸落整页产生明显抖动 | 异步顶部栏使用轻量本地同步快照在首帧占位渲染，接口回传后静默校对，过期立即清除 | [04](./04-ui-ux-and-visual-acceptance.md) §二.3 | `PROMOTED` |
| `EVO-003` | 宽屏适配 | 顶部横幅内层写死窄宽度导致超宽屏呈现「中间一截、关闭按钮飘远」、暗底暗字累眼 | 横幅全宽通栏与导航左右边线齐平，右侧「倒计时 + CTA + 关闭」紧密成组，高对比配色 | [04](./04-ui-ux-and-visual-acceptance.md) §二.4–5 | `PROMOTED` |
| `EVO-004` | 原型纯净 | 模拟网页预览画布内部误放内部路由标记与自检清单，易与真实产品 UI 混淆 | 预览画布内仅放纯净真实用户界面，演示开关与技术说明一律置于画布外部工具栏 | [04](./04-ui-ux-and-visual-acceptance.md) §三.4 | `PROMOTED` |
| `EVO-005` | 布局耦合 | 次级通知条误隐藏全站活动横幅，或顶部新增条未扣除高度导致全屏聊天页底部输入框被顶出 | 统一常驻策略或严格仅高优告警让位，并导出 CSS 高度变量供全屏页扣高 | [04](./04-ui-ux-and-visual-acceptance.md) §二.4 | `PROMOTED` |
| `EVO-006` | 缓存并发 | 共享缓存回源绑定单客户端 `r.Context()`，单人关页导致全局缓存污染或信号量占满 | 回源一律使用 `context.WithoutCancel` + 有界超时 + `singleflight.DoChan`；错误/残缺响应禁入缓存 | [03](./03-architecture-and-anti-regression.md) §二 | `PROMOTED` |
| `EVO-007` | 分页对账 | 长窗口全量单次拉取撞穿第三方分页上限致对账停摆；复用旧字段语义埋下破坏风险 | 改用按日/按批增量切片 + 完整分页才推进游标或清旧行；严禁语义冲突复用旧字段，增量 DDL 先扩列后切流 | [03](./03-architecture-and-anti-regression.md) §一.4 / §三 | `PROMOTED` |
| `EVO-008` | 外部接口 | 受限 API 密钥调全量端点返回 `403`，且过期自动取消单清空了部分顶层错误字段 | 动手前先实测真实密钥权限与多形态返回；使用获授权的展开查询并做好字段兜底 | [03](./03-architecture-and-anti-regression.md) §四.4 | `PROMOTED` |
| `EVO-009` | 内容风控 | 外部社区因跨站同质发文/营销腔重触发删帖限流；缺少真实一手数据支撑 | 强制「一渠道一原创」、双道去 AI 味、先研究平台受众与一手数据、遇风控立即熔断停发、先审稿后发布 | [06](./06-growth-content-ads-and-community.md) §一–二 | `PROMOTED` |
| `EVO-010` | SEO 卫生 | 将短期活动与临时权益塞进 SSR、`llms*.txt`、目录或开源 PR，结束后残留过时信息 | 短促纯客户端渲染；年度更新刷标题年份并保留真实历史核查日；目录/PR/Sitemap 保持干净 URL 禁加 UTM | [06](./06-growth-content-ads-and-community.md) §三 | `PROMOTED` |
| `EVO-011` | 广告风控 | 广告促销表单无匹配语义枚举且账户处于复审敏感期，盲加素材触发二次拒审 | 新增促销扩展前必核表单枚举并先查近期拒审与申诉态；不扰动稳定学习期；敏感期先净化触发词 | [06](./06-growth-content-ads-and-community.md) §四 | `PROMOTED` |
| `EVO-012` | 邮件送达 | 退信率接近预警阈值时向全量历史邮箱群发促销信可能伤及核心交易邮件送达 | 退信接近预警线时严禁冷促销群发，改走站内横幅 + 铃铛 + 更新页 + 社群触达 | [06](./06-growth-content-ads-and-community.md) §五.3 | `PROMOTED` |
| `EVO-013` | 产品体验 | 面向新客的核心体验页做成后台表格味，缺少历史搜索、耗尽引导与跨账号隔离 | C 端页面立产品标杆；覆盖全部极端边界；本地存储按账号物理隔离；独立 `worktree` 分支打磨复审再合入 | [01](./01-multi-track-org-and-control-tower.md) §一 + [02](./02-lifecycle-gates-and-dual-review.md) Gate 05 | `PROMOTED` |
| `EVO-014` | 浏览器卫生 | 完成核验后大量临时标签页未关占用资源；沙箱剪贴板未必透传桌面 | 临时新建标签页即完即关（禁误关用户业务页）；手动上传提供平铺目录 + 资源管理器定位 + 可复制路径块 | [05](./05-deploy-ops-security-and-hygiene.md) §四–五 | `PROMOTED` |
| `EVO-015` | 双盲互审 | 执行线核现况挖出发起单漏掉的 P0/P1 暗坑；独立复审拦截共享组件回归与构建隐患 | 高风险任务固定走「A 发起 -> B 核现况补洞 -> A 放行 -> B 施工 -> A 独立复审 diff/单测/实机 -> 放行上线」闭环 | [02](./02-lifecycle-gates-and-dual-review.md) Gate 03 / 07 | `PROMOTED` |
| `EVO-016` | 跨线定位 | 跨线提示词无直达链接，混用英文缩写前缀导致左侧会话栏难以区分 | 代码块正上方必附直达链接；统一 2 字规范角色前缀命名 | [core-os.md](../../../rules/AGENTS.md) + [copyable-prompts-codeblock.md](../../copyable-prompts-codeblock/SKILL.md) + [01](./01-multi-track-org-and-control-tower.md) | `PROMOTED` |
| `EVO-017` | 执行果断 | 回复偶现「以后再做 / 选做 / 留待下次」导致明确该做的改进拖延积压 | 明确禁用拖延措辞；权限内该做的立即完成，不做的直接砍掉 | [core-os.md](../../../rules/AGENTS.md) + [02](./02-lifecycle-gates-and-dual-review.md) Gate 02 | `PROMOTED` |
| `EVO-018` | 票据序锚 | 多条分线并发互转提示词缺乏时间锚点、收发方向、波次顺序与覆盖标记 | 回复首行附 `YYYY-MM-DD HH:mm`；跨线块上方附直达链接/时机/单号/`覆盖 HH:mm 旧版`，块内首行带固定票据头，同目标未发单自动合并 | [core-os.md](../../../rules/AGENTS.md) + [copyable-prompts-codeblock.md](../../copyable-prompts-codeblock/SKILL.md) + [01](./01-multi-track-org-and-control-tower.md) §四 | `PROMOTED` |
| `EVO-019` | 防串时核实 | 并行分线已完成上线，另一对话仅凭旧摘要继续将其误报为「未做 / 待拍板」 | 提及任何未做项、缺陷、阻断、配置、线上或外部平台状态前必须先实时核查真态；未实查不断言，查不到明说未核实 | [core-os.md](../../../rules/AGENTS.md) + [01](./01-multi-track-org-and-control-tower.md) + [02](./02-lifecycle-gates-and-dual-review.md) | `PROMOTED` |
| `EVO-020` | 回执闭环 | 仅定回执格式而未强制完工主动输出回执，致合批多单收口后发起线与看板失步 | 承接跨线单完工或遇阻必须主动给对应发起线（合批多单逐线）输出带直达链接的回执块并同步看板，未回执不算闭环 | [core-os.md](../../../rules/AGENTS.md) + [copyable-prompts-codeblock.md](../../copyable-prompts-codeblock/SKILL.md) + [01](./01-multi-track-org-and-control-tower.md) §四 + [02](./02-lifecycle-gates-and-dual-review.md) Gate 11 | `PROMOTED` |
| `EVO-021` | 接单必审 | 总纲「低风险直接执行」表述易被误读为小改交接单可跳过开发线核查盲目照做 | 所有跨线交接单 100% 接单必先独立审核；仅审后确认零隐患的低风险小改直接施工，中高风险或审出隐患一律先停手回执定案 | [core-os.md](../../../rules/AGENTS.md) + [02](./02-lifecycle-gates-and-dual-review.md) Gate 02/03 | `PROMOTED` |
| `EVO-022` | 互联可点 | 规则、手册与蓝图文件互相引用时仍为纯文本，查阅时无法一键跳转关联文件 | 新建或编辑 MD 文件时引用同包或本机既有 `.md` 一律写成可点击链接（跨项目占位模板除外） | [core-os.md](../../../rules/AGENTS.md) + [07](./07-rule-taxonomy-and-evolution.md) §二.6 | `PROMOTED` |
| `EVO-023` | 建线 SOP | 原手册仅规定何时拆线与命名，缺失新项目创建、初始化、置顶与归档对话流程 | 确立 6 步建对话 SOP：起步只置顶双线、查重、显式绑项目、6 要素初始提示词、双向建册、退役优先归档禁误删 | [core-os.md](../../../rules/AGENTS.md) + [01](./01-multi-track-org-and-control-tower.md) §五 + [07](./07-rule-taxonomy-and-evolution.md) §三 | `PROMOTED` |
| `EVO-024` | 浏览器卫生 | 原规则偏重多渠道 SEO 场景，未强调全部浏览器操作均须动前记原页、用完即关 | 升级为全场景通用硬规：动前记原页清单，任务结束立即关闭本次打开/用完的全部标签页，严禁误关用户原有业务页，仅留唯一待用户接力页 | [core-os.md](../../../rules/AGENTS.md) + [browser-tab-cleanup.md](../../browser-tab-cleanup/SKILL.md) + [05](./05-deploy-ops-security-and-hygiene.md) §五.2 | `PROMOTED` |
| `EVO-025` | 自主进化 | 开源规则用户需要独立于维护者的个人习惯演化闭环，避免升级覆盖私有偏好 | 交付双轨隔离（`profile.json` + `personal-rules.md` + `evolution-local.md`）、非破坏性 `--init-profile` 与 4 端 `setup_evolution.py` 定时生成器 | [core-os.md](../../../rules/AGENTS.md) + [07](./07-rule-taxonomy-and-evolution.md) §二 + [指南](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/SELF_EVOLUTION.zh-CN.md) | `PROMOTED` |
| `EVO-026` | 项目开局与重构 | 仅靠文档很难让新用户从第 1 个对话就管好新老项目，老项目对话易混乱且怕误删 | 落地总控唯一建线 + `scripts/bootstrap_project.py`（`init`/`refactor`/`spawn`）与 `agentops-init` 技能：先预览对照表、老 `AGENTS.md` 仅无损追加、零永久删除仅可逆归档、保留老对话发校准卡片 | [core-os.md](../../../rules/AGENTS.md) + [agentops-init.md](../../agentops-init/SKILL.md) + [01](./01-multi-track-org-and-control-tower.md) §五 + [指南](https://github.com/zhongweiv/agent-ops-os/blob/main/docs/PROJECT_LIFECYCLE.zh-CN.md) | `PROMOTED` |
