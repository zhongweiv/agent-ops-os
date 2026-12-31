# 四区物理规则隔离

当全局总纲、个人习惯、团队规范和本机临时状态全部混塞进同一个 `AGENTS.md` 时，升级必然覆盖自定义、规则必然互相打架。AgentOps OS 用四区物理分目录彻底解决。

## 目录与优先级契约

| 分区 | 规范路径 | 维护主体 | 是否入 Git | 优先级 |
| --- | --- | --- | --- | --- |
| **Zone 1 · 全局上游 OS** | `~/.agent-ops-os/repo/`（编译为各端插件/托管块） | 上游 `AgentOps OS` | 否 | **1（基线）** |
| **Zone 2 · 个人全局习惯** | `~/.agent-ops-os/local-rules/`（`personal-rules.md`、`evolution-local.md`、`profile.json`） | 开发者个人 | 否 | **2** |
| **Zone 3 · 项目团队规范** | `<project>/.agentops/rules/project-rules.md` + 薄索引 `AGENTS.md` + `DESIGN.md` | 团队共享 | **是** | **3** |
| **Zone 4 · 本机私有态** | `<project>/.local/`（`control-tower.md`、`bus/REQ-XX.json`、`overrides.md`、`evolution-local.md`） | 本机私有 | **严禁入库** | **4（最高）** |

```text
~/.agent-ops-os/
  bin/agentops(.cmd)             # 全局统一命令入口
  repo/                          # Zone 1 · 全局上游 OS
  local-rules/                   # Zone 2 · 升级永不覆盖
    personal-rules.md
    evolution-local.md
    profile.json

<项目根目录>/
  AGENTS.md                      # Zone 3 · 薄索引（< 12 KB）
  DESIGN.md                      # Zone 3 · 设计令牌与双主题锁
  .agentops/rules/
    project-rules.md             # Zone 3 · 项目团队自定义规范
  .local/                        # Zone 4 · 已加入 .gitignore
    control-tower.md
    bus/REQ-XX.json
    overrides.md
    bootstrap-prompts/
```

## 不可降级的安全底线

更高分区可以覆盖风格、工具链、分支策略和评审严格度，但**严禁削弱核心安全底线**：

- 零密钥、私钥、个人邮箱与内部凭据泄露。
- 删资源、付费调用、外发邮件/帖子及扩权操作必经人工确认。
- 重复历史对话一律可逆归档，严禁永久硬删。
- `.local/` 严禁提交入库。

## 自动冲突体检（`agentops doctor`）

随时运行 `agentops doctor --project .`，一次检出：

1. `.local/` 是否正确写入 `.gitignore` 且零文件误入 Git（多仓根目录外置 `.local/` 自动识别免误报）。
2. `AGENTS.md` 是否已接入治理且小于 `12 KB`，未整段复制全局总纲。
3. 跨区互斥指令：分支策略冲突（`main-only` vs `no-direct-main`）、部署冲突（零停机 vs 原地重建容器）、安全底线降级（跳过双盲评审、允许强推、允许提交 `.env`）。
4. `.local/bus/` 中是否存在未闭环工单。
5. 连接 Antigravity `ConversationService` 时自动检测重复分线与置顶配额（`<= 2`）。
