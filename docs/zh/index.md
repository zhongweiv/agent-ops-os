# AgentOps OS

**让多条 AI 编程对话像成熟工程团队一样协作。**

<p>
  <img src="https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/assets/brand-mark.svg" alt="GetAPI.PRO" width="18" height="18" align="absmiddle" />
  &nbsp;由 <a href="https://getapi.pro" target="_blank" rel="noopener"><strong>GetAPI.PRO</strong></a>（统一 AI 模型 API 网关）开源 &mdash; 源自日常多线生产工程实战。
</p>

AgentOps OS 把一份干净的双语单源（常驻核心 `< 12 KB`）编译适配 **9 大 AI 编程工具**，通过**唯一写权与双盲互审**防止撞车、**四区目录隔离**避免规则打架、**零复制工单总线（`agentops send`）**消除手动复制粘贴，并自带**纯本地每周自主进化引擎**。

<div class="ao-hero-grid" markdown>

<a class="ao-card" href="guide/quickstart/">
  <strong>30 秒快速上手</strong>
  <span>一次安装获得全局 <code>agentops</code> 命令，一句话开局或无损整理老项目。</span>
</a>

<a class="ao-card" href="guide/multi-track/">
  <strong>多线协作与工单总线</strong>
  <span>总控唯一建线，工单本地持久化并直推唤醒 Antigravity 对话。</span>
</a>

<a class="ao-card" href="guide/rule-zones/">
  <strong>四区规则隔离</strong>
  <span>全局基线、个人习惯、团队规范、本机私有态分目录存放，升级永不覆盖。</span>
</a>

<a class="ao-card" href="guide/self-evolution/">
  <strong>本地自主进化</strong>
  <span>离线流式挖掘本机日志、自动打码脱敏，每周沉淀专属习惯草稿。</span>
</a>

</div>

## 一图看懂架构

![AgentOps OS 架构总览](https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/assets/architecture-overview.png)

## 为什么选择 AgentOps OS

| 多对话常见痛点 | AgentOps OS 核心机制 |
| --- | --- |
| 常驻规则悄悄膨胀，超预算被客户端静默截断 | 单源编译后每个客户端常驻核心严格小于 `12,000 B` |
| 两条线同时改同一仓，或凭旧摘要误报已上线 | 仅 `【开发】` 独占主仓写权；接单必先核查实时 `git` 与源码 |
| 来回复制长提示词漏发，不知道到底闭环没 | `agentops send` 写入 `.local/bus/REQ-XX.json` 并经 `agentapi` 直推唤醒 |
| 升级覆盖项目规则或个人习惯 | 四区物理隔离 + 托管块幂等安装与无损卸载 |

## 下一步阅读

- 先看 [快速上手](./guide/quickstart.md)，30 秒装好统一命令 `agentops`。
- 阅读 [多线协作与工单总线](./guide/multi-track.md) 与 [专家自驱与四波次编排](./guide/role-mastery.md)。
- 查阅 [CLI 命令参考](./reference/cli.md) 了解全部参数与用法。
- 切换英文：[English Documentation](../index.md)。

---

## 由 GetAPI.PRO 开源

<div class="ao-card">
  <strong><img src="https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/assets/brand-mark.svg" alt="GetAPI.PRO" width="16" height="16" align="absmiddle" /> &nbsp;<a href="https://getapi.pro" target="_blank" rel="noopener">GetAPI.PRO</a></strong>
  <span>统一 AI 模型 API 网关：原生协议直连、统一余额覆盖主流文本、图像、视频与语音模型、零数据留存。&middot; <a href="https://getapi.pro/models" target="_blank" rel="noopener">模型目录</a> &middot; <a href="https://getapi.pro/docs" target="_blank" rel="noopener">API 文档</a> &middot; <a href="https://github.com/getapi-pro" target="_blank" rel="noopener">GitHub</a></span>
</div>
