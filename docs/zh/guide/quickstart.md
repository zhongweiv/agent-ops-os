# 30 秒快速上手

一次安装即可获得统一的 `agentops` 命令，无论新建仓库还是接管已有老项目，都能在不删任何历史记录的前提下建立秩序。

## 1. 一键安装

=== "macOS / Linux"

    ```sh
    curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | \
      sh -s -- --tool antigravity --lang zh --scope global
    export PATH="$HOME/.agent-ops-os/bin:$PATH"
    agentops --version
    ```

=== "Windows（PowerShell）"

    ```powershell
    git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
    & "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang zh -Scope global
    $env:Path = "$HOME\.agent-ops-os\bin;" + $env:Path
    agentops --version
    ```

把 `antigravity` 替换为 `claude`、`codex`、`cursor`、`gemini`、`universal` 或 `all` 即可适配对应工具。

!!! tip "先在单个仓库试水"
    传 `--scope project`（或 `-Scope project`），仅向当前仓库写入托管块与自包含脚本，不影响你的全局环境。

## 2. 新项目开局或老项目无损重构

直接在项目第 1 个对话里说一句话：

- **新项目**：`按 AgentOps OS 初始化这个项目：把当前对话置顶为总控，自动创建开发线。`
- **老项目**：`按 AgentOps OS 体检并重构这个老项目的对话和职责，先给我看迁移表，不要删任何老对话。`

或在项目根目录直接执行 `agentops`：

```sh
# 新项目（自动识别项目类型并匹配 minimal / engineering 预设）
agentops init --project . --lang zh --preset auto --with-design --apply

# 老项目：先只读预览对照表，确认后再 --apply 执行（零永久删除）
agentops refactor --project . --lang zh
agentops refactor --project . --lang zh --apply
```

## 3. 发送第一张零复制工单并体检

```sh
# 创建 REQ-01、自动同步 .local/control-tower.md 并直推唤醒目标对话
agentops send --project . --from coordinator --to dev \
  --title "修复重试退避" --mode commit-push \
  --body "先核实时代码与调用方，补齐单测。"

# 100% 确定性查看未闭环与超期工单（告别翻聊天猜）
agentops status --project . --open-only --stale-hours 24

# 1 秒体检：.gitignore、AGENTS.md 体积、跨区冲突与未结单
agentops doctor --project .
```

完整评审闭环见 [多线协作与工单总线](./multi-track.md)，参数明细见 [CLI 命令参考](../reference/cli.md)。
