<div align="center">
  <img src="./assets/hero-banner.png" alt="AgentOps OS" width="100%" />
  <br /><br />
  <h3>让多条 AI 编程对话像成熟工程团队一样协作。</h3>
  <p>双盲互审、四区规则隔离、零复制工单总线、本地自主进化 &mdash; 一套轻量内核（<code>&lt; 12 KB</code>）适配 9 大 AI 编程工具。</p>
  <p>
    <img src="./assets/brand-mark.svg" alt="GetAPI.PRO" width="18" height="18" align="absmiddle" />
    &nbsp;由 <a href="https://getapi.pro"><strong>GetAPI.PRO</strong></a>（统一 AI 模型 API 网关）开源 &mdash; 源自日常多线生产工程实战。
  </p>
  <p>
    <a href="https://getapi.pro"><img src="https://img.shields.io/badge/Built%20by-GetAPI.PRO-0F172A?style=flat-square&labelColor=0D9488" alt="Built by GetAPI.PRO" /></a>
    <a href="https://zhongweiv.github.io/agent-ops-os/zh/"><img src="https://img.shields.io/badge/Docs-%E5%9C%A8%E7%BA%BF%E6%96%87%E6%A1%A3-0F766E?style=flat-square" alt="在线文档" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/releases"><img src="https://img.shields.io/github/v/release/zhongweiv/agent-ops-os?style=flat-square&color=38BDF8" alt="Release" /></a>
    <a href="https://github.com/zhongweiv/agent-ops-os/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/zhongweiv/agent-ops-os/ci.yml?branch=main&style=flat-square&label=CI" alt="CI" /></a>
    <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0F172A?style=flat-square" alt="MIT License" /></a>
  </p>
  <p>
    <a href="./README.md">English</a> &middot; <strong>简体中文</strong>
    &nbsp;&nbsp;|&nbsp;&nbsp;
    <a href="https://zhongweiv.github.io/agent-ops-os/zh/">文档站</a> &middot;
    <a href="#quickstart">快速上手</a> &middot;
    <a href="#architecture">核心架构</a> &middot;
    <a href="#clients">9 端适配</a> &middot;
    <a href="#documentation">指南索引</a>
  </p>
</div>

---

## 为什么是 AgentOps OS

只靠一个越来越长的 `AGENTS.md` / `CLAUDE.md`，一旦进入多对话并行真实开发就会失控。AgentOps OS 用四条硬机制替代凭感觉堆提示词：

| 多对话常见痛点 | AgentOps OS 核心解法 |
| --- | --- |
| 常驻规则悄悄膨胀，超预算被客户端静默隐藏 | 单源编译后每个客户端常驻核心严格 `< 12 KB` |
| 多条线同时改代码，或凭旧摘要误报已上线 | 唯一 `【开发】` 写权；接单必先核查实时 `git` 与源码 |
| 来回粘贴长提示词漏发，不知到底闭环没 | `agentops send` 写 `.local/bus/REQ-XX.json` 并直推唤醒 Antigravity 对话 |
| 升级覆盖项目规则或个人习惯 | 四区物理分目录隔离 + 托管块幂等安装与无损卸载 |

<a id="architecture"></a>
## 一图看懂核心架构

<p align="center">
  <img src="./assets/architecture-overview.png" alt="AgentOps OS 架构总览：多线工单总线、四区规则隔离与本地自主进化" width="100%" />
</p>

| 分区 | 规范路径 | 维护主体 | 是否入 Git | 优先级 |
| --- | --- | --- | --- | --- |
| **Zone 1 &middot; 全局基线** | `~/.agent-ops-os/repo/` | 上游更新 | 否 | 1（基线） |
| **Zone 2 &middot; 个人习惯** | `~/.agent-ops-os/local-rules/` | 你自己 | 否 | 2（升级保留） |
| **Zone 3 &middot; 项目规范** | `.agentops/rules/project-rules.md` + 薄 `AGENTS.md` | 团队共享 | 是 | 3 |
| **Zone 4 &middot; 本机私有态** | `.local/`（`control-tower.md`、`bus/REQ-XX.json`） | 本机 | 严禁入库 | 4（最高） |

> 零密钥泄露、高危/付费/外发必确认、重复对话可逆归档等**安全底线在任何更高分区均不可降级**。

<a id="quickstart"></a>
## 30 秒快速上手

### 1. 一键安装统一命令 `agentops`

**macOS / Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | \
  sh -s -- --tool antigravity --lang zh --scope global
export PATH="$HOME/.agent-ops-os/bin:$PATH"
```

**Windows（PowerShell）**

```powershell
git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
& "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang zh -Scope global
$env:Path = "$HOME\.agent-ops-os\bin;" + $env:Path
```

把 `antigravity` 替换为 `claude`、`codex`、`cursor`、`gemini`、`universal` 或 `all` 即可适配对应工具。

### 2. 新项目开局 or 老项目无损重构

在项目第 1 个对话直接用自然语言触发，或在仓库根目录直接运行：

```sh
# 新项目（自动识别单仓与多仓结构，自动匹配 minimal 或 engineering 预设）
agentops init --project . --lang zh --with-design --apply

# 老项目（先只读预览迁移表，确认后再执行，零永久删除）
agentops refactor --project . --lang zh
agentops refactor --project . --lang zh --apply
```

### 3. 免复制自动传票与 1 秒体检

```sh
agentops send --project . --from coordinator --to dev \
  --title "修复重试退避" --mode commit-push \
  --body "先核实时代码与调用方，补齐单测。"

agentops status --project . --open-only --stale-hours 24
agentops doctor --project .
```

```text
Created REQ-01 -> .local/bus/REQ-01.json
State: OPEN | Push: delivered (native) to 22222222

AgentOps OS Doctor | Project: my-app | Type: web | main @ a1b2c3d
  [PASS] gitignore .local/        ok
  [PASS] Zone3 .agentops/rules/   ok
  [PASS] no duplicated global OS  ok
  [PASS] no cross-zone conflicts  ok
  [WARN] ticket bus closure       1 open ticket(s) in .local/bus/
```

<a id="clients"></a>
## 自适应预设与 9 大客户端适配

| 预设 | 适用场景 | 启用角色 | 验收重点 |
| --- | --- | --- | --- |
| `minimal` | CLI 工具、脚本、库 | `【总控】`、`【开发】` | 退出码、`--dry-run`、跨平台路径、SemVer |
| `engineering` | 应用、网页、游戏、接口 | 双主线 + 按需 `排障 / 基建 / 特性分支` | 多视口 CLS、安全区、HiDPI、帧率、`-race`/DDL |
| `full-ops` | 商业产品与增长 | 再按需 `运营 / 搜索 / 渠道 / 广告 / 邮箱` | 每日止损、发文先审稿、退信防护 |

| 客户端 | 接入方式（幂等托管，零覆盖） |
| --- | --- |
| **Antigravity** | 原生插件 + `agentapi` 无损 UTF-8 直推唤醒 + `ConversationService` 建线/重构 |
| **Claude Code** | `skills/` + `CLAUDE.agent-ops-os.md` + `CLAUDE.md` 托管 `@` 导入 |
| **OpenAI Codex CLI** | `skills/` + `AGENTS.md` 托管块 |
| **Cursor** | 防冲突前缀 `.cursor/rules/agentops-*.mdc` + `.agents/skills/` |
| **Gemini CLI** | `skills/` + `GEMINI.md` 托管块 |
| **Windsurf &middot; Copilot &middot; Cline &middot; OpenCode** | `.windsurfrules`、`.github/copilot-instructions.md`、`AGENTS.md` 与 `.clinerules/agent-ops-os.md` |

> [!TIP]
> **默认全局生效，随时可关、可无损卸载。** 传 `--scope project` 可仅在单个仓库试用；Antigravity 中可在 `customization://agent-ops-os` 实时关闭。执行 `agentops uninstall --tool all` 仅剥离托管块与白名单技能，100% 保留你自有规则、自定义技能与非 `agentops-` 前缀的 Cursor `.mdc`（加 `--purge` 才同步清理 `~/.agent-ops-os/local-rules/` 与 `bin/`）。

<a id="documentation"></a>
## 在线文档站与高频口令

完整可搜索双语文档站：**[zhongweiv.github.io/agent-ops-os/zh/](https://zhongweiv.github.io/agent-ops-os/zh/)**

| 使用指南 | 参考手册 |
| --- | --- |
| [30 秒快速上手](./docs/zh/guide/quickstart.md) | [CLI 命令参考（`agentops`）](./docs/zh/reference/cli.md) |
| [多线协作与工单总线](./docs/zh/guide/multi-track.md) | [架构设计、10 重 CI 门禁与双系统测试](./docs/zh/reference/architecture.md) |
| [四区规则隔离](./docs/zh/guide/rule-zones.md) | [7 章实战手册与演进日志（`EVO-001` 至 `EVO-039`）](./core/zh/playbook/references/evolution-log.md) |
| [本地自主进化引擎](./docs/zh/guide/self-evolution.md) | [测试与验证矩阵（三系统 CI 与 `agentops verify`）](./docs/zh/reference/testing.md) |
| [9 端适配与无损卸载](./docs/zh/guide/clients.md) | [15 份专项按需模块](./core/zh/modules/) &middot; [高频口令](./docs/zh/guide/tips.md) |

<details>
  <summary><strong>4 条最高频直接复制口令</strong></summary>

  - **新项目开局**：`按 AgentOps OS 初始化这个项目：置顶当前对话为总控，自动识别类型并创建开发线。`
  - **老项目无损整理**：`先只读运行 agentops refactor 给我看迁移表，绝不覆盖 AGENTS.md，也不删任何老对话。`
  - **高风险派单**：`用 agentops send 给开发发一张 plan-only 工单处理 <目标>，先核实时源码与调用方。`
  - **查未闭环与冲突**：`运行 agentops status --open-only 和 agentops doctor，列出所有未结单和冲突。`
</details>

<details>
  <summary><strong>纯本地自主进化（离线零遥测）</strong></summary>

  `agentops evolve` 按行流式扫描 Antigravity / Codex / Claude 会话日志（32 MB 尾部有界窗口），过滤模板噪音、本地打码邮箱/URL/路径/密钥/IP，并将候选规则写入 `~/.agent-ops-os/reports/`。通过 `agentops schedule` 一键生成 Antigravity（默认 `--reuse-conversation`）、Windows 任务计划、macOS `launchd` 或 Linux `cron` 周任务。详见 [自主进化指南](./docs/zh/guide/self-evolution.md)。
</details>

---

## 由 GetAPI.PRO 开源

<table>
  <tr>
    <td width="56" align="center" valign="middle">
      <a href="https://getapi.pro"><img src="./assets/brand-mark.svg" alt="GetAPI.PRO" width="36" height="36" /></a>
    </td>
    <td>
      <strong><a href="https://getapi.pro">GetAPI.PRO</a></strong> &mdash; 统一 AI 模型 API 网关：原生协议直连、统一余额覆盖主流文本、图像、视频与语音模型、零数据留存。<br />
      <sub>AgentOps OS 提炼自 GetAPI.PRO 的日常多对话研发、双盲互审发版与零停机运维实践。全部私有数据、密钥与内部配置已彻底剥离，由 Ubuntu + macOS + Windows 三系统 10 重自动化门禁与真实安装器端到端测试持续把关。</sub><br />
      <sub><a href="https://getapi.pro">GetAPI.PRO</a> &middot; <a href="https://getapi.pro/models">模型目录</a> &middot; <a href="https://getapi.pro/docs">API 文档</a> &middot; <a href="https://github.com/getapi-pro">GitHub</a></sub>
    </td>
  </tr>
</table>

<p align="center">
  <sub><a href="./LICENSE">MIT License</a> &middot; Copyright &copy; 2027 zhongweiv &middot; <a href="./CONTRIBUTING.md">参与贡献</a> &middot; <a href="./SECURITY.md">安全策略</a> &middot; <a href="./CHANGELOG.md">更新日志</a></sub>
</p>
