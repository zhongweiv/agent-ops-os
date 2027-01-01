# 专家自驱、MECE 唯一主责与四波次编排

自 **v2.0.0** 起，AgentOps OS 将每条分线从「被动接单工具人」升级为**扛结果的全球一线岗位负责人**，同时 100% 跨项目通用、绝不生搬硬套。

## 一、双层防生搬硬套架构

| 层级 | 存储位置 | 内容 |
| --- | --- | --- |
| **第一层：通用专家认知内核** | `core/{en,zh}/modules/role-mastery.md` + `08-role-mastery-and-growth-flywheel.md` | 7 步专家认知闭环、证据卡门禁、6 维断层尸检与 9 大职能通用方法论 |
| **第二层：项目动态作战卡** | `.local/roles/<role>-os.md`（不入库，按项目现场生成） | 项目基因、**明确不做清单（Kill-List）**、MECE 主责域/资产、北极星、14 天 60/20/20 滚动计划与 ICE 扩张池 |

把同一套专家内核从 API 网关换到移动 App、桌面工具或独立游戏：**思考方式 100% 复用，具体战术 0% 照抄**。

## 二、MECE 一责一主铁律（严禁多对话共管）

- 每个业务域、外部账号、渠道、代码仓与北极星指标在 `.local/roles/<role>-os.md`（`owned_domains`、`owned_assets`）中严格有且仅有 **1 条唯一主责分线**。
- 误建或错派任务严禁顺手另起一套进度：立即通过 `agentops send` 转交唯一主责分线，并对误建的重复对话执行可逆归档。
- `agentops doctor` 自动扫描并拦截任何被 `>= 2` 条分线同时声明的主责域或资产。

## 三、四波次 DAG 拓扑编排（上游先行防空转）

| 波次 | 角色 | 输入 | 输出 |
| --- | --- | --- | --- |
| **Wave 1：一手信号采集** | `debug`、`infra`、`mail`、`ads` | 报错日志、云账单/上游定价、邮箱、在投广告数据 | `.local/signals/<role>.json` |
| **Wave 2：用户真相诊断** | `ops` | Wave 1 + 漏斗、工单、社群真提问 | 分群流失诊断与客户之声 |
| **Wave 3：增长与工程供给** | `seo`、`dist`、`dev` | Wave 1 + 2 弹药与已批 `REQ-*` | 高意图页面、生态 PR 与工程交付 |
| **Wave 4：总控统筹把关** | `coordinator` | 全部上游信号 + `agentops relay` | `<= 15 KB` 驾驶舱、单线深审与 1 页决策单 |

一键生成错峰计划（默认 `balanced` 方案 A，或选 `daily` 方案 B）：

```sh
agentops schedule --mode project-waves --project . --preset auto --cadence balanced --client antigravity --lang zh --tz Asia/Shanghai
```

## 四、总控单线深度复盘与纠偏熔断

防止任何分线滑向虚荣忙碌（发稿篇数、提交数量或零预算空转巡检）：

```sh
agentops audit-track --project . --role all --lang zh
agentops audit-track --project . --role seo --lang zh --emit-ticket
```

- **弃用定时彻底删除（不留停用堆砌）**：凡已弃用、被替代或长期零预算空转的定时任务，一律直接删除（如需留痕可将原配置归档至 `.local/archive/`），严禁仅设为停用长期堆积在定时看板里。

## 五、极简经营驾驶舱（`<= 15 KB`）

`agentops doctor` 强制检查 `.local/control-tower.md <= 15 KB`，历史流水统一归档至 `.local/archive/`，让所有分线秒读战略全局。
