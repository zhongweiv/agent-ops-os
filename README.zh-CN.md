<div align="center">
  <img src="./assets/hero-banner.png" alt="AgentOps OS - 可自进化的多线 AI Agent 协作操作系统" width="100%" />
  <h1>AgentOps OS</h1>
  <p><strong>可自进化的多线 AI Agent 协作操作系统（支持 Antigravity、Claude Code、Codex 与 Cursor）。</strong></p>
  <p>
    <a href="./README.md">English</a> |
    <a href="./README.zh-CN.md">简体中文</a>
  </p>
  <p>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0F172A.svg" alt="MIT License" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml"><img src="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/releases"><img src="https://img.shields.io/github/v/release/zhongweiv/agent-ops-os?color=38BDF8" alt="Release" /></a>
    <img src="https://img.shields.io/badge/Clients-6%20IDEs%20%26%20CLIs-1E293B.svg" alt="6 IDEs & CLIs" />
    <img src="https://img.shields.io/badge/Always--On-%3C%2012%20KB-0F766E.svg" alt="常驻规则小于 12 KB" />
    <img src="https://img.shields.io/badge/Privacy-100%25%20%E7%BA%AF%E6%9C%AC%E5%9C%B0%E8%84%B1%E6%95%8F-0F172A.svg" alt="100% 纯本地脱敏" />
  </p>
  <p>
    <a href="#why">核心痛点</a> &bull;
    <a href="#bootstrap">开局与老项目重构</a> &bull;
    <a href="#self-evolution">自主进化引擎</a> &bull;
    <a href="#install">一键安装</a> &bull;
    <a href="#clients">6 端适配</a> &bull;
    <a href="#deep-dive">深读目录</a> &bull;
    <a href="#safety">隐私与门禁</a>
  </p>
</div>

---

大多数 `AGENTS.md`、`CLAUDE.md`、`GEMINI.md` 或 Cursor Rules 方案一旦进入多对话并行真实开发就会快速失控：常驻规则膨胀超预算被静默隐藏、一个对话凭旧摘要误报另一个对话已上线的任务、小改交接跳过代码核查直接改崩主线、干完活不回执导致看板断环。

**AgentOps OS** 用**一份干净的中英双语核心源**自动编译适配 **6 大主流 AI 编程工具**（`Antigravity`、`Claude Code`、`OpenAI Codex CLI`、`Cursor`、`Gemini CLI` 及 `Windsurf` / `Copilot` / `Cline` / `OpenCode`），内置 **12 关双盲互审生命周期**、**`< 12 KB` 常驻层体积护栏**，以及**完全不依赖维护者的本地自主进化引擎**，让规则持续贴合你自己的工作习惯。

<a id="why"></a>
## 为什么需要 AgentOps OS

| 真实多线协作痛点 | AgentOps OS 的工程解法 |
| --- | --- |
| 常驻规则越写越胖，超预算后被客户端静默隐藏 | 四层规则归属法，编译后常驻核心严格 `< 12 KB`，长规范按场景加载 |
| 多对话并行时凭旧摘要误报「还没做 / 待拍板」 | 全局防串时红线：提及任何待办或故障前必须先查最新源码/线上/看板真态 |
| 「小改」交接单跳过审核，直接照做埋下回归 | 接单 100% 必先独立核查源码与调用方；中高风险或审出暗坑一律停手定案 |
| 跨线互转提示词混淆时间、顺序、版本与回执 | 固定时间戳票据头、直达链接、波次标记、覆盖声明与强制双向回执闭环 |
| 原地重启生产容器引发 `502` 抖动与磁盘堆积 | 通用 6 步零停机切流 + 单份最近成功回滚备份留存 |
| 团队换个 AI 编程工具就要重写一套规范 | 一份核心源（`core/zh` 与 `core/en`）一键生成 6 端原生适配包 |

<a id="bootstrap"></a>
## 一句话初始化新项目 &amp; 无损重构老项目

不用再纠结第 1 个对话怎么开、老项目一堆杂乱对话怎么理。AgentOps OS 只守一条铁律：**先立 `【总控】`，其余一切分线一律由 `【总控】` 创建、查重与登记看板。**

```sh
# 新项目一键开局：置顶总控 + 创建置顶开发线 + 写 AGENTS.md 与看板
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py init --project . --lang zh --with-design --apply

# 老项目无损体检与重构（默认先出只读对照表，零永久删除仅可逆归档）
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang zh
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py refactor --project . --lang zh --apply

# 后续仅由总控按需增开专职/特性分线
python ~/.agent-ops-os/repo/scripts/bootstrap_project.py spawn --role debug --project . --lang zh --apply
```

也可在项目第一个对话里直接说：**`按 AgentOps OS 初始化这个新项目`** 或 **`按 AgentOps OS 重构这个老项目的对话和职责，不要删对话`**。Antigravity 原生自动整理对话并写入直达链接；Claude Code、Codex、Cursor、Gemini CLI 等客户端自动在 `.local/bootstrap-prompts/` 生成可复制开场与角色校准卡片。详见 [docs/PROJECT_LIFECYCLE.zh-CN.md](./docs/PROJECT_LIFECYCLE.zh-CN.md)。

<a id="self-evolution"></a>
## 用户自主进化引擎（完全不依赖维护者）

你**无需等待或依赖作者的个人习惯和上游发版**。AgentOps OS 采用双轨隔离设计，让公共工程基线与你的个人习惯叠加层各自演进、升级互不覆盖：

```mermaid
flowchart LR
    subgraph UP["上游公共基线（install update 随时同步）"]
        S["双语单源 (core/zh 与 core/en)"] --> B["build_adapters.py"]
        B --> IDE["6 端原生适配包 (< 12 KB 核心)"]
    end

    subgraph ME["你的私有进化轨（升级永不覆盖）"]
        L["本机日志 (Antigravity / Claude / Codex)"] --> M["mine_evolution.py (纯离线 + 自动脱敏)"]
        P["~/.agent-ops-os/profile.json"] --> M
        M --> R["私有候选周报 (~/.agent-ops-os/reports/)"]
        R --> O["personal-rules.md 与 evolution-local.md"]
    end

    O -->|"个人习惯叠加层"| IDE
```

10 秒启动你自己的每周进化闭环：

```sh
# 1. 非破坏性初始化 ~/.agent-ops-os/profile.json、personal-rules.md 与 evolution-local.md
python scripts/mine_evolution.py --init-profile

# 2. 只读干跑预览本机高频纠偏与个人习惯信号（自动打码脱敏）
python scripts/mine_evolution.py --dry-run

# 3. 生成纯本地每周定时任务（antigravity | windows-task | macos-launchd | linux-cron）
python scripts/setup_evolution.py --client antigravity --lang zh --tz Asia/Shanghai --day sun --hour 22
```

完整自定义与 4 端定时配置说明见 [docs/SELF_EVOLUTION.zh-CN.md](./docs/SELF_EVOLUTION.zh-CN.md)。

<a id="install"></a>
## 5 秒一键安装与无损升级

### Windows（PowerShell）

```powershell
# 克隆后安装中文全局 Antigravity 插件，并同步生成每周自主进化任务
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang zh -Scope global -WithEvolution -Timezone Asia/Shanghai
```

### macOS / Linux

```sh
# 全局安装并自动初始化个人自主进化配置
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool antigravity --lang zh --scope global

# 安装时同步生成每周本地定时任务
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool claude --lang zh --with-evolution --tz Asia/Shanghai
```

将 `--tool` / `-Tool` 替换为 `antigravity`、`claude`、`codex`、`cursor`、`gemini`、`universal` 或 `all` 即可适配对应工具；加 `--scope project` / `-Scope project` 可装入团队项目仓库 `.agents/` 目录随代码共享。

### 随时同步最新版（绝不覆盖你的私有规则）

```sh
sh ~/.agent-ops-os/repo/install.sh update --tool antigravity --lang zh
```

项目独有的 `AGENTS.md`、`DESIGN.md`、`.local/control-tower.md`、私人云护栏、`profile.json`、`personal-rules.md` 与 `evolution-local.md` 在升级时**永不被覆盖**。

<a id="clients"></a>
## 6 大客户端兼容矩阵

| 客户端 | 适配产物 | 个人规则叠加方式 | 兼容说明 |
| --- | --- | --- | --- |
| **Antigravity** | 原生插件（`adapters/antigravity-zh/` 与 `adapters/antigravity/`） | 精炼要点写入 `~/.gemini/config/rules/`（总 `always_on < 16 KB`） | **100% 满血**（含建对话 6 步 SOP） |
| **Claude Code** | `CLAUDE.md` + `skills/*/SKILL.md` | `@~/.agent-ops-os/local-rules/personal-rules.md` | 约 95%（多终端 / `worktree` 分线协作） |
| **OpenAI Codex CLI** | `AGENTS.md` + `skills/*/SKILL.md` | 在 `~/.codex/AGENTS.md` 引用 | 约 95% |
| **Cursor** | `AGENTS.md` + `.cursor/rules/*.mdc` | 同步至 `.cursor/rules/99-personal.mdc` | 约 90% |
| **Gemini CLI** | `GEMINI.md` + `skills/*/SKILL.md` | 在 `~/.gemini/GEMINI.md` 引用 | 约 90% |
| **Windsurf / Copilot / OpenCode / Cline** | `AGENTS.md` + `.windsurfrules` + `.github/copilot-instructions.md` | 追加精炼条目（私有内容加入 `.gitignore`） | 约 85–90% |

<a id="deep-dive"></a>
## 深读目录

<details>
  <summary><strong>协作与交付手册（7 章 + 26 条脱敏实战经验）</strong></summary>

  - 常驻总纲：[core/zh/core-os.md](./core/zh/core-os.md)
  - [01 · 多线组织架构、建对话 6 步 SOP 与总控看板](./core/zh/playbook/references/01-multi-track-org-and-control-tower.md)
  - [02 · 全生命周期 12 关交付与双盲互审](./core/zh/playbook/references/02-lifecycle-gates-and-dual-review.md)
  - [03 · 架构反回归、稳定性、安全与数据严谨规范](./core/zh/playbook/references/03-architecture-and-anti-regression.md)
  - [04 · UI/UE、视觉一致性与多端验收规范](./core/zh/playbook/references/04-ui-ux-and-visual-acceptance.md)
  - [05 · 零停机发布、安全授权、工具路由与卫生规范](./core/zh/playbook/references/05-deploy-ops-security-and-hygiene.md)
  - [06 · 增长、内容、SEO/GEO、广告与社群运营规范](./core/zh/playbook/references/06-growth-content-ads-and-community.md)
  - [07 · 四层规则分类法、双轨自主进化协议与冷启动](./core/zh/playbook/references/07-rule-taxonomy-and-evolution.md)
  - [演进日志（`EVO-001` 至 `EVO-026`）](./core/zh/playbook/references/evolution-log.md)
</details>

<details>
  <summary><strong>14 份专项规范模块（<code>core/zh/modules/</code>）</strong></summary>

  - [agentops-init.md](./core/zh/modules/agentops-init.md)（新项目开局、老项目无损重构与总控建线）
  - [pre-change-deep-audit.md](./core/zh/modules/pre-change-deep-audit.md)（改前七维深度审查）
  - [zero-downtime-deploy.md](./core/zh/modules/zero-downtime-deploy.md)（零停机部署与单份备份）
  - [paid-testing-policy.md](./core/zh/modules/paid-testing-policy.md)（付费调用审批控制）
  - [dev-delivery-status-report.md](./core/zh/modules/dev-delivery-status-report.md)（交付三态清单）
  - [copyable-prompts-codeblock.md](./core/zh/modules/copyable-prompts-codeblock.md)（跨线票据与回执）
  - [seo-geo-content-standards.md](./core/zh/modules/seo-geo-content-standards.md)（SEO/GEO 与内容标准）
  - [mobile-content-formatting.md](./core/zh/modules/mobile-content-formatting.md)（`375px` 手机排版）
  - [visual-generation-craft.md](./core/zh/modules/visual-generation-craft.md)（双尺度配图质检）
  - [browser-and-desktop-routing.md](./core/zh/modules/browser-and-desktop-routing.md)（浏览器与桌面路由）
  - [browser-tab-cleanup.md](./core/zh/modules/browser-tab-cleanup.md)（标签页用完即关）
  - [proactive-browser-check.md](./core/zh/modules/proactive-browser-check.md)（主动浏览器核验）
  - [deliverable-folder-open.md](./core/zh/modules/deliverable-folder-open.md)（交付目录自动定位）
  - [manual-upload-shortcut.md](./core/zh/modules/manual-upload-shortcut.md)（手动上传一键交棒）
</details>

<details>
  <summary><strong>起步与自主进化模板（<code>templates/</code>）</strong></summary>

  - [project-AGENTS.md](./templates/project-AGENTS.md)：项目级 Layer D 规则模板
  - [project-DESIGN.md](./templates/project-DESIGN.md)：视觉令牌与双主题锁定模板
  - [control-tower.template.md](./templates/control-tower.template.md)：多线总控看板模板
  - [cloud-safety.example.md](./templates/cloud-safety.example.md)：本地私有云护栏示例
  - [evolution-local.template.md](./templates/evolution-local.template.md)：私有项目演进日志模板
  - [personal-rules.template.md](./templates/personal-rules.template.md)：个人习惯叠加层模板
  - [evolution-profile.example.json](./templates/evolution-profile.example.json)：自定义信号正则、额外日志路径与脱敏词表
</details>

<a id="safety"></a>
<details>
  <summary><strong>隐私安全与 9 重 CI 校验门 FAQ</strong></summary>

  - **`mine_evolution.py` 会上传我的聊天记录吗？** 绝不会。脚本仅按增量游标只读扫描本机 `.jsonl` 日志，落盘前自动打码邮箱、网址、路径、密钥与 IP（以及你自定义的 `custom_redactions`），输出至 `~/.agent-ops-os/reports/`。
  - **`setup_evolution.py` 会自动改动或推送 GitHub 吗？** 绝不会。所有生成的定时任务仅更新你本机的 `~/.agent-ops-os/local-rules/`。
  - **9 重门禁分别校验什么？** （1）隐私零泄露；（2）相对链接与 HTML `<img>` 路径；（3）`core/en` 与 `core/zh` 1:1 双语对齐；（4）编译核心严格 `< 12 KB`；（5）Antigravity `plugin.json` 字段白名单；（6）禁用符号与用词卫生；（7）Git 提交作者安全；（8）`1280x640` PNG 封面完整性与双语 `docs/` 成对；（9）6 端适配产物零漂移。
  - **提 PR 前如何本地复核？**

    ```sh
    python scripts/build_adapters.py
    python scripts/validate.py --check-adapters
    ```
</details>

## 参与贡献与安全

详见 [CONTRIBUTING.md](./CONTRIBUTING.md)、[SECURITY.md](./SECURITY.md) 与 [CHANGELOG.md](./CHANGELOG.md)。

## 开源协议

[MIT](./LICENSE) - Copyright (c) 2027 zhongweiv
