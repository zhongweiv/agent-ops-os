<div align="center">
  <img src="./assets/hero-banner.png" alt="AgentOps OS - 可自进化的多线 AI Agent 协作操作系统" width="100%" />
  <h1>AgentOps OS</h1>
  <p><strong>可自进化的多线 AI Agent 协作操作系统：覆盖网页、移动 App、桌面端、游戏与后端全品类，一键适配 9 大 AI 编程工具。</strong></p>
  <p>
    <a href="./README.md">English</a> |
    <a href="./README.zh-CN.md">简体中文</a>
  </p>
  <p>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0F172A.svg" alt="MIT License" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml"><img src="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/releases"><img src="https://img.shields.io/github/v/release/zhongweiv/agent-ops-os?color=38BDF8" alt="Release" /></a>
    <img src="https://img.shields.io/badge/Clients-9%20IDEs%20%26%20CLIs-1E293B.svg" alt="9 IDEs & CLIs" />
    <img src="https://img.shields.io/badge/Always--On-%3C%2012%20KB-0F766E.svg" alt="常驻规则小于 12 KB" />
    <img src="https://img.shields.io/badge/Privacy-100%25%20%E7%BA%AF%E6%9C%AC%E5%9C%B0%E8%84%B1%E6%95%8F-0F172A.svg" alt="100% 纯本地脱敏" />
  </p>
  <p><sub>源自 <a href="https://getapi.pro">GetAPI.pro</a> 全栈工程与多线运营的日常生产实战，持续反哺开源。</sub></p>
  <p>
    <a href="#quickstart">1 分钟上手教程</a> &bull;
    <a href="#zones">四区隔离防打架</a> &bull;
    <a href="#bus">零复制工单总线</a> &bull;
    <a href="#tips">实战技巧与口令</a> &bull;
    <a href="#self-evolution">自主进化引擎</a> &bull;
    <a href="#clients">9 端自动加载</a> &bull;
    <a href="#deep-dive">深读目录</a> &bull;
    <a href="#safety">隐私与门禁</a>
  </p>
</div>

---

大多数 `AGENTS.md`、`CLAUDE.md`、`GEMINI.md` 或 Cursor Rules 方案一旦进入多对话并行真实开发就会失控：常驻规则膨胀超预算被静默隐藏、凭旧摘要误报已上线任务、小改跳过代码核查、手动来回粘贴长提示词漏发且不知是否闭环、全局规范和项目自定义规范混放互相打架。

**AgentOps OS** 用**一份干净的中英双语单源**自动编译适配 **9 大主流 AI 编程工具**（`Antigravity`、`Claude Code`、`OpenAI Codex CLI`、`Cursor`、`Gemini CLI`、`Windsurf`、`GitHub Copilot`、`Cline`、`OpenCode`），自带**四区目录物理隔离**、**一句话新项目开局与老项目无损重构**、**零复制工单状态机（`ticket_bus.py`）**、**全品类 3 档预设**以及**纯本地流式自主进化引擎**。

<a id="quickstart"></a>
## 1 分钟保姆级上手教程

### 第 1 步：一键安装（幂等托管块，绝不覆盖你已有规则）

```powershell
# Windows（PowerShell）
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang zh -Scope global -WithEvolution -Timezone Asia/Shanghai
```

```sh
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool antigravity --lang zh --scope global
```

把 `antigravity` 替换为 `claude`、`codex`、`cursor`、`gemini`、`universal` 或 `all` 即可安装对应工具；加 `--scope project` 会把可独立运行的脚本一并打入 `.agents/`，同事克隆仓库直接可用。

### 第 2 步：新项目开局 or 老项目无损重构

打开项目第 1 个对话直接说一句话：

- **新项目**：`按 AgentOps OS 初始化这个新项目，把当前对话确立并置顶为总控，自动创建并置顶开发线。`
- **老项目**：`按 AgentOps OS 体检并重构这个老项目的对话和职责，先给我看迁移对照表，不要删任何老对话。`

也可直接执行命令（脚本已自包含打进技能目录，无需依赖全局仓库路径）：

```sh
# 自动识别 web / mobile / desktop / game / backend / cli 并匹配轻重预设
python ./scripts/bootstrap_project.py init --project . --lang zh --preset auto --with-design --apply

# 老项目：先只读体检对照表，确认后再 --apply 执行（零永久删除）
python ./scripts/bootstrap_project.py refactor --project . --lang zh
python ./scripts/bootstrap_project.py refactor --project . --lang zh --apply
```

### 第 3 步：零复制自动传票 & 1 秒防冲突体检

```sh
# 总控派单给开发（Antigravity 下自动调用 agentapi send-message 唤醒对方）
python ./scripts/ticket_bus.py send --project . --from coordinator --to dev \
  --title "修复重试退避" --mode commit-push --body "先核实时代码与调用方，补齐单测。"

# 100% 确定性查看哪些单未闭环或已超期（告别翻聊天猜）
python ./scripts/ticket_bus.py status --project . --open-only --stale-hours 24

# 1 秒体检：.local 防入库、AGENTS.md 防膨胀、跨区规则防打架、重复对话检测
python ./scripts/bootstrap_project.py doctor --project .
```

<a id="zones"></a>
## 四区目录物理隔离（全局规范 vs 个人习惯 vs 项目自定义，永不打架）

```text
~/.agent-ops-os/
  repo/                          # Zone 1 · 全局上游 OS（仅 `install update` 刷新本区）
  local-rules/
    personal-rules.md            # Zone 2 · 个人全局习惯叠加层（升级永不覆盖）
    evolution-local.md           # Zone 2 · 跨项目私有避坑日志
    profile.json                 # Zone 2 · 自定义挖掘正则、日志路径与脱敏词表

<你的项目根目录>/
  AGENTS.md                      # Zone 3 · 项目薄索引（严禁整段复制全局总纲正文）
  DESIGN.md                      # Zone 3 · 品牌令牌与双主题锁（入 Git）
  .agentops/rules/
    project-rules.md             # Zone 3 · 项目团队自定义规范（入 Git 共享）
  .local/                        # Zone 4 · 本机私有态（.gitignore 严禁入库，最高本地态）
    control-tower.md             #          分线花名册与共享台账
    bus/REQ-XX.json              #          持久化跨线工单状态机
    overrides.md                 #          本机临时覆盖项（可选）
    bootstrap-prompts/           #          跨客户端开场与角色校准卡片
```

**裁决优先级**：`Zone 4 (.local/) > Zone 3 (.agentops/rules/ & AGENTS.md) > Zone 2 (~/.agent-ops-os/local-rules/) > Zone 1 (全局 OS)`。零密钥泄露、删资源/付费/外发必确认、对话可逆归档禁误删等**安全底线在任何分区均不可降级**；运行 `bootstrap_project.py doctor` 可自动检出 `.local/` 误入库、`AGENTS.md` 复制膨胀与跨区互斥指令冲突。

## 3 档预设覆盖全品类项目

| 预设 | 适用类型 | 启用分线与专属验收基线 |
| --- | --- | --- |
| `minimal` | CLI 工具、脚本、开源库、个人工具 | `【总控】+【开发】`（确定性退出码、`--dry-run`、跨平台路径、SemVer） |
| `engineering` | 网页、移动 App、桌面端、游戏、后端接口 | 双主线 + 按需 `排障 / 基建 / 特性分支`（自动匹配多端视口与 CLS、安全区与离线、HiDPI 与升级保配、帧率与存档兼容、`-race` 与增量 DDL） |
| `full-ops` | 完整商业 SaaS 与增长团队 | 再按需开启 `运营 / 搜索 / 渠道 / 广告 / 邮箱`（含每日止损闸门与退信保护） |

<a id="bus"></a>
## 零复制工单总线（告别手动复制长提示词）

| 档位 | 适用场景 | 传话与闭环方式 |
| --- | --- | --- |
| **档位 A** | Antigravity 常驻分线 | `ticket_bus.py` 写 `.local/bus/REQ-XX.json` 并自动调用 `agentapi send-message` 直推唤醒对方 |
| **档位 B** | 单次大任务并发冲刺 | 使用原生 `/swarm`（共享消息板自动唤醒）或 `run_workflow`（强类型返回） |
| **档位 C** | Claude Code / Codex / Cursor / Gemini CLI | 复用同一份 `.local/bus/REQ-XX.json`，跨窗口只需粘贴 1 句 `执行 .local/bus/REQ-XX.json` |

完整步骤见 [docs/PROJECT_LIFECYCLE.zh-CN.md](./docs/PROJECT_LIFECYCLE.zh-CN.md)。

<a id="tips"></a>
## 实战使用技巧与高频口令（开箱即用）

### 6 个高频场景直接复制口令

| 场景 | 直接发给对话的 1 句话 |
| --- | --- |
| 新项目开局 | `按 AgentOps OS 初始化这个新项目：把当前对话置顶为总控，自动识别项目类型并创建置顶开发线。` |
| 老项目整理 | `先只读体检这个老项目并给我看迁移对照表，不要覆盖原有 AGENTS.md，也不要删任何老对话。` |
| 总控派活（免粘贴） | `用 ticket_bus.py 给开发发一张 plan-only 工单处理 <目标>，要求先查实时源码和调用方抓暗坑。` |
| 查未闭环与冲突 | `跑一遍 ticket_bus.py status --open-only 和 bootstrap_project.py doctor，列出所有未结单和规则冲突。` |
| 拍板推翻重构 | `这套重构已拍板：彻底删掉废弃死码（Git 留史），一次扫清全部调用方。` |
| 把习惯沉淀为规则 | `把这条偏好写入 Zone 2 个人规则（或团队共享的 Zone 3 .agentops/rules/project-rules.md），顺便跑一次 doctor。` |

### 8 条真正省心的实战技巧

1. **起步只开 2 条线，别第 1 天开 9 个空对话。** 新项目只置顶 `【总控】` + `【开发】`；等真的出现每天重复巡检（邮箱/广告/SEO）或长周期大功能时，再由总控按需 `spawn` 拆线。
2. **按风险选协作方式，别杀鸡用牛刀。** 明确无副作用小改直接找 `【开发】`（仍会先核源码再改）；改计费/鉴权/DDL/接口契约必先走 `plan-only` 双盲评审；多天大功能另开 `git worktree`；一次性批量核查直接用 `/swarm` 或 `run_workflow`。
3. **`AGENTS.md` 保持薄索引，按角色配模型省钱又快。** 别把全局 OS 全文贴进项目 `AGENTS.md`，细则放 `.agentops/rules/` 与按需技能，让常驻上下文一直轻快（`< 12 KB`）。总控与开发用 `pro`，高频例行巡检用 `flash`。
4. **老项目零恐惧迁移。** 一定先跑不带 `--apply` 的 `refactor` 看迁移表；保留下来的老对话把 `.local/bootstrap-prompts/calibration-*.md` 贴进去，既保留历史上下文又立住新边界；多余重复对话只做可逆归档，随时能找回。
5. **规矩放对分区，升级和协作永不打架。** 个人语气/汇报偏好放 Zone 2（`~/.agent-ops-os/local-rules/personal-rules.md`），团队技术栈/分支/发布规范放 Zone 3（`.agentops/rules/project-rules.md`），本机私有别名与工单放 Zone 4（`.local/`）；觉得规矩互相矛盾时立刻跑 `doctor`。
6. **不拿构建通过当验收完成。** 页面改动必看真实多端/双主题渲染截图；改了共享后端接口必附网页/App/桌面/游戏/SDK 消费端 1:1 契约扇出清单；配图与媒体素材先在本地生成并验收过关再上传服务器。
7. **让每周自进化保持清爽。** 先跑 `mine_evolution.py --dry-run` 核验信号，再往 `profile.json` 里加你自己的正则与私有脱敏词；定时任务保持默认 `--reuse-conversation` 复用同一条对话，别让侧栏一年冒出 50 个相同标题。
8. **先单项目试水，随时可无损撤退。** 想先在一个仓里体验就加 `--scope project`；不用了跑 `uninstall` 只剥离托管块和白名单技能，绝不误删你自己的规则、自定义技能和自有 Cursor `.mdc`。

<a id="self-evolution"></a>
## 用户自主进化引擎（完全不依赖维护者）

```mermaid
flowchart LR
    subgraph UP["Zone 1 · 上游公共基线（install update 随时同步）"]
        S["双语单源 (core/zh 与 core/en)"] --> B["build_adapters.py"]
        B --> IDE["9 端适配包 (< 12 KB 核心)"]
    end

    subgraph ME["Zone 2 · 你的私有进化轨（升级永不覆盖）"]
        L["流式本机日志 (Antigravity / Codex / Claude)"] --> M["mine_evolution.py (32 MB 限流 + 自动脱敏)"]
        P["~/.agent-ops-os/profile.json"] --> M
        M --> R["私有候选周报 (~/.agent-ops-os/reports/)"]
        R --> O["personal-rules.md 与 evolution-local.md"]
    end

    O -->|"个人习惯叠加层"| IDE
```

```sh
python scripts/mine_evolution.py --init-profile
python scripts/mine_evolution.py --dry-run
python scripts/setup_evolution.py --client antigravity --lang zh --tz Asia/Shanghai --day sun --hour 22
```

支持 `antigravity`（默认加 `--reuse-conversation` 复用同一对话，不堆垃圾会话）、`windows-task`、`macos-launchd` 与 `linux-cron`。详见 [docs/SELF_EVOLUTION.zh-CN.md](./docs/SELF_EVOLUTION.zh-CN.md)。

<a id="clients"></a>
## 9 大客户端真落地自动加载矩阵

| 客户端 | `install_helper.py` 自动接线方式（幂等托管块） | 自包含独立脚本 |
| --- | --- | --- |
| **Antigravity** | 原生插件（`adapters/antigravity-zh/` 与 `adapters/antigravity/`） | 已内置 |
| **Claude Code** | `skills/` + `CLAUDE.agent-ops-os.md` + `CLAUDE.md` 托管 `@` 导入 | 已内置 |
| **OpenAI Codex CLI** | `skills/` + `AGENTS.md` 托管块 | 已内置 |
| **Cursor** | 带 `agentops-` 前缀防冲突 `.cursor/rules/agentops-*.mdc` + `.agents/skills/` | 已内置 |
| **Gemini CLI** | `skills/` + `GEMINI.md` 托管块 | 已内置 |
| **Windsurf / Copilot / Cline / OpenCode** | 幂等托管块写入 `AGENTS.md`、`.windsurfrules`、`.github/copilot-instructions.md` + `.clinerules/agent-ops-os.md` | 已内置 |

### 随时无损升级

```sh
sh ~/.agent-ops-os/repo/install.sh update --tool antigravity --lang zh
```

### 默认生效范围、临时关闭与一键无损卸载

- **默认全局生效吗？** 是，默认 `--scope global` 对本机所有项目生效。若只想在单个项目试用、完全不影响其他项目，安装时改传 `--scope project`。
- **临时关闭**：在 Antigravity 中前往 Plugins / 自定义扩展页一键关闭 `AgentOps OS`（`customization://agent-ops-os`，实时生效无需重启）；其他客户端可按单项目安装。
- **一键无损卸载**：仅剥离 `<!-- agent-ops-os:start --> ... <!-- agent-ops-os:end -->` 托管块和白名单内的 AgentOps OS 技能目录，**100% 保留你原有的规则正文、自定义技能和自有 Cursor `.mdc` 文件**；默认保留 `~/.agent-ops-os/local-rules/` 个人习惯数据，只有显式加上 `--purge` / `-Purge` 才会彻底清空：

```sh
# macOS / Linux（加 --purge 一并清空 personal-rules.md / profile.json / 候选报告）
sh ~/.agent-ops-os/repo/install.sh uninstall --tool all
sh ~/.agent-ops-os/repo/install.sh uninstall --tool all --purge
```

```powershell
# Windows PowerShell（加 -Purge 一并清空个人叠加层与本地定时配置文件）
& "$HOME\.agent-ops-os\repo\install.ps1" -Action uninstall -Tool all
& "$HOME\.agent-ops-os\repo\install.ps1" -Action uninstall -Tool all -Purge
```

<a id="deep-dive"></a>
## 深读目录

<details>
  <summary><strong>协作与交付手册（7 章 + 34 条脱敏实战经验）</strong></summary>

  - 常驻总纲：[core/zh/core-os.md](./core/zh/core-os.md)
  - [01 · 多线组织架构、3 档预设与零复制工单总线](./core/zh/playbook/references/01-multi-track-org-and-control-tower.md)
  - [02 · 全生命周期 12 关交付与双盲互审](./core/zh/playbook/references/02-lifecycle-gates-and-dual-review.md)
  - [03 · 架构反回归、多端契约扇出与死码清理](./core/zh/playbook/references/03-architecture-and-anti-regression.md)
  - [04 · UI/UE、全品类验收矩阵与全状态横扫](./core/zh/playbook/references/04-ui-ux-and-visual-acceptance.md)
  - [05 · 零停机发布、复用巡检会话与卫生规范](./core/zh/playbook/references/05-deploy-ops-security-and-hygiene.md)
  - [06 · 增长、内容、SEO/GEO、每日止损广告与社群](./core/zh/playbook/references/06-growth-content-ads-and-community.md)
  - [07 · 四层分类法、四区物理隔离与双轨自主进化](./core/zh/playbook/references/07-rule-taxonomy-and-evolution.md)
  - [演进日志（`EVO-001` 至 `EVO-034`）](./core/zh/playbook/references/evolution-log.md)
</details>

<details>
  <summary><strong>15 份专项规范模块（<code>core/zh/modules/</code>）</strong></summary>

  - [agentops-init.md](./core/zh/modules/agentops-init.md)（3 档预设、开局、老项目重构与 `doctor` 体检）
  - [agentops-bus.md](./core/zh/modules/agentops-bus.md)（零复制工单状态机与 `agentapi` 直推）
  - [pre-change-deep-audit.md](./core/zh/modules/pre-change-deep-audit.md)
  - [zero-downtime-deploy.md](./core/zh/modules/zero-downtime-deploy.md)
  - [paid-testing-policy.md](./core/zh/modules/paid-testing-policy.md)
  - [dev-delivery-status-report.md](./core/zh/modules/dev-delivery-status-report.md)
  - [copyable-prompts-codeblock.md](./core/zh/modules/copyable-prompts-codeblock.md)
  - [seo-geo-content-standards.md](./core/zh/modules/seo-geo-content-standards.md)
  - [mobile-content-formatting.md](./core/zh/modules/mobile-content-formatting.md)
  - [visual-generation-craft.md](./core/zh/modules/visual-generation-craft.md)
  - [browser-and-desktop-routing.md](./core/zh/modules/browser-and-desktop-routing.md)
  - [browser-tab-cleanup.md](./core/zh/modules/browser-tab-cleanup.md)
  - [proactive-browser-check.md](./core/zh/modules/proactive-browser-check.md)
  - [deliverable-folder-open.md](./core/zh/modules/deliverable-folder-open.md)
  - [manual-upload-shortcut.md](./core/zh/modules/manual-upload-shortcut.md)
</details>

<details>
  <summary><strong>起步与四区隔离模板（<code>templates/</code>）</strong></summary>

  - [project-rules.template.md](./templates/project-rules.template.md)（Zone 3 项目团队规范 `.agentops/rules/project-rules.md`）
  - [project-AGENTS.md](./templates/project-AGENTS.md)（仓库薄索引）
  - [project-DESIGN.md](./templates/project-DESIGN.md)（品牌令牌与双主题锁）
  - [control-tower.template.md](./templates/control-tower.template.md)（Zone 4 看板）
  - [cloud-safety.example.md](./templates/cloud-safety.example.md)（私有云安全示例）
  - [evolution-local.template.md](./templates/evolution-local.template.md)（私有项目演进日志）
  - [personal-rules.template.md](./templates/personal-rules.template.md)（Zone 2 个人习惯叠加层）
  - [evolution-profile.example.json](./templates/evolution-profile.example.json)（自定义正则与脱敏配置）
</details>

<a id="safety"></a>
<details>
  <summary><strong>隐私安全与 10 重 CI 校验门 FAQ</strong></summary>

  - **`mine_evolution.py` 会上传日志或被超大文件卡死吗？** 绝不会。采用按行流式读取 + 32 MB 尾部有界窗口，精准解析 Antigravity / Codex / Claude 真实日志格式并过滤初始化模板噪音，落盘前本地打码，仅输出至 `~/.agent-ops-os/reports/`。
  - **`ticket_bus.py` 会绕过高危审批吗？** 绝不会。仅通过 `agentapi send-message` 唤醒目标对话，删资源、付费、外发、权限变更仍需你亲自确认。
  - **10 重门禁校验什么？** （1）隐私零泄露（公开署名白名单仅限 README/CHANGELOG）；（2）相对链接与 `<img>` 断链；（3）中英 1:1 对齐；（4）编译核心 `< 12 KB`；（5）`plugin.json` 字段白名单；（6）禁用符号与地域词；（7）Git 提交作者安全；（8）`1280x640` PNG 封面与双语文档成对；（9）全部脚本与内嵌脚本 `py_compile` 语法 + 模块名零冲突；（10）适配产物零漂移。
</details>

## 项目缘起（Origin）

AgentOps OS 提炼自 [GetAPI.pro](https://getapi.pro) 的日常多对话生产研发、双盲互审发版、零停机运维与多渠道增长实战。全部商业私有数据、密钥、内部域名与上游配置已彻底剥离并受 10 重自动化隐私门禁死锁，仅向社区分享真正可复用的工程协作操作系统。

## 开源协议

[MIT](./LICENSE) - Copyright (c) 2027 zhongweiv | 参阅 [CONTRIBUTING.md](./CONTRIBUTING.md)、[SECURITY.md](./SECURITY.md) 与 [CHANGELOG.md](./CHANGELOG.md)。
