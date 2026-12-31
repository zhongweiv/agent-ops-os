<div align="center">
  <img src="./adapters/antigravity/assets/logo.svg" alt="AgentOps OS" width="84" height="84" />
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
  </p>
</div>

---

大多数 `AGENTS.md` / `CLAUDE.md` 方案一旦进入真实多对话并行生产协作就会快速失控：常驻规则膨胀超预算被静默隐藏、一个对话误报另一个对话已经上线的任务、小改交接跳过代码核查直接改崩主线、干完活不回执导致看板断环。

**AgentOps OS** 用**一份干净的中英双语核心源**自动编译适配 **6 大主流 AI 编程工具**，内置 **12 关双盲互审生命周期**、**严格 `< 12 KB` 常驻层体积护栏**，以及**纯本地跨项目定时进化矿机**，把重复踩过的坑持续沉淀为可执行的团队规范。

## 为什么需要 AgentOps OS

| 真实多线协作痛点 | AgentOps OS 的工程解法 |
| --- | --- |
| 常驻规则越写越胖，超预算后被客户端静默隐藏 | 四层规则归属法，编译后常驻核心严格 `< 12 KB`，长规范按场景加载 |
| 多对话并行时凭旧摘要误报「还没做 / 待拍板」 | 全局防串时红线：提及任何待办或故障前必须先查最新源码/线上/看板真态 |
| 「小改」交接单跳过审核，直接照做埋下回归 | 接单 100% 必先独立核查源码与调用方；中高风险或审出暗坑一律停手定案 |
| 跨线互转提示词混淆时间、顺序、版本与回执 | 固定时间戳票据头、直达链接、波次标记、覆盖声明与强制双向回执闭环 |
| 原地重启生产容器引发 `502` 抖动与磁盘堆积 | 通用 6 步零停机切流 + 单份最近成功回滚备份留存 |
| 团队换个 AI 编程工具就要重写一套规范 | 一份核心源（`core/zh` 与 `core/en`）一键生成 6 端原生适配包 |

## 核心架构

```mermaid
flowchart TD
    S["单源中英双语规范 (core/zh 与 core/en)"] --> C["build_adapters.py"]
    C --> A1["Antigravity 原生插件"]
    C --> A2["Claude Code (CLAUDE.md + skills)"]
    C --> A3["Codex CLI (AGENTS.md + skills)"]
    C --> A4["Cursor (.cursor/rules/*.mdc)"]
    C --> A5["Gemini CLI (GEMINI.md + skills)"]
    C --> A6["Universal (Windsurf / Copilot / OpenCode / Cline)"]

    L["本地会话日志 (Antigravity / Claude Code / Codex)"] --> M["mine_evolution.py (纯离线 + 自动脱敏)"]
    M --> R["私有候选周报 (~/.agent-ops-os/reports/)"]
    R --> V["validate.py (7 重隐私/断链/双语/预算门禁)"]
    V --> S
```

## 5 秒一键安装与升级

### Windows（PowerShell）

```powershell
# 克隆后安装中文全局 Antigravity 插件
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang zh -Scope global
```

### macOS / Linux

```sh
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | sh -s -- --tool antigravity --lang zh --scope global
```

把 `--tool` 换成 `claude`、`codex`、`cursor`、`gemini`、`universal` 或 `all` 即可适配对应工具；加 `--scope project` 可装入团队项目仓库的 `.agents/` 目录随代码共享。

### 随时同步最新版（绝不覆盖你的私有规则）

```sh
sh ~/.agent-ops-os/repo/install.sh update --tool antigravity --lang zh
```

项目独有的 `AGENTS.md`、`DESIGN.md`、`.local/control-tower.md`、私人云账号护栏与 `evolution-local.md` 在升级时完全不受影响。

## 6 大客户端兼容矩阵

| 客户端 | 适配产物 | 兼容说明 |
| --- | --- | --- |
| **Antigravity** | 原生插件（`adapters/antigravity-zh/` 与 `adapters/antigravity/`） | **100% 满血**（含建对话 6 步 SOP 与定时挖矿） |
| **Claude Code** | `CLAUDE.md` + `skills/*/SKILL.md` | 约 95%（多终端 / `worktree` 分线协作） |
| **OpenAI Codex CLI** | `AGENTS.md` + `skills/*/SKILL.md` | 约 95% |
| **Cursor** | `AGENTS.md` + `.cursor/rules/*.mdc` | 约 90% |
| **Gemini CLI** | `GEMINI.md` + `skills/*/SKILL.md` | 约 90% |
| **OpenCode / Cline / Windsurf / Copilot** | `AGENTS.md` + `.windsurfrules` + `.github/copilot-instructions.md` | 约 85–90% |

## 仓库核心内容直达

- **常驻总纲**：[core/zh/core-os.md](./core/zh/core-os.md)
- **协作与交付手册（7 章 + 24 条脱敏实战经验）**：
  - [01 · 多线组织架构、建对话 6 步 SOP 与总控看板](./core/zh/playbook/references/01-multi-track-org-and-control-tower.md)
  - [02 · 全生命周期 12 关交付与双盲互审](./core/zh/playbook/references/02-lifecycle-gates-and-dual-review.md)
  - [03 · 架构反回归、稳定性、安全与数据严谨规范](./core/zh/playbook/references/03-architecture-and-anti-regression.md)
  - [04 · UI/UE、视觉一致性与多端验收规范](./core/zh/playbook/references/04-ui-ux-and-visual-acceptance.md)
  - [05 · 零停机发布、安全授权、工具路由与卫生规范](./core/zh/playbook/references/05-deploy-ops-security-and-hygiene.md)
  - [06 · 增长、内容、SEO/GEO、广告与社群运营规范](./core/zh/playbook/references/06-growth-content-ads-and-community.md)
  - [07 · 四层规则分类法、自动进化协议与冷启动](./core/zh/playbook/references/07-rule-taxonomy-and-evolution.md)
  - [演进日志（`EVO-001` 至 `EVO-024`）](./core/zh/playbook/references/evolution-log.md)
- **13 份专项规范模块**：[`core/zh/modules/`](./core/zh/modules/pre-change-deep-audit.md)（改前七维审查、零停机部署、付费测试控制、SEO/GEO、手机 `375px` 排版、双尺度验图、跨线票据、交付三态报告与浏览器卫生）。
- **起步模板**：[`templates/`](./templates/project-AGENTS.md)（含项目 `AGENTS.md`、`DESIGN.md`、`.local/control-tower.md`、本地私有云护栏示例与 `evolution-local.md`）。

## 跨全项目每周定时进化矿机（纯本地自动脱敏）

```sh
python scripts/mine_evolution.py --dry-run
python scripts/mine_evolution.py
```

脚本按增量游标离线扫描本机全部项目的 Antigravity、Claude Code 与 Codex 会话日志，落盘前自动对邮箱、网址、路径、密钥和 IP 打码，跨 `>=2` 个不同对话重复出现的信号自动标记为 `HIGH`，输出至 `~/.agent-ops-os/reports/`，零数据上传。

## 本地构建与 7 重门禁校验

```sh
python scripts/build_adapters.py
python scripts/validate.py --check-adapters
```

详情请参阅 [CONTRIBUTING.md](./CONTRIBUTING.md)、[SECURITY.md](./SECURITY.md) 与 [CHANGELOG.md](./CHANGELOG.md)。

## 开源协议

[MIT](./LICENSE) - Copyright (c) 2027 zhongweiv
