# Quickstart (30 Seconds)

Install AgentOps OS once, get the unified `agentops` command on your machine, and organize either a brand-new repository or an existing multi-chat project without deleting anything.

## 1. Install

=== "macOS / Linux"

    ```sh
    curl -fsSL https://raw.githubusercontent.com/zhongweiv/agent-ops-os/main/install.sh | \
      sh -s -- --tool antigravity --lang en --scope global
    export PATH="$HOME/.agent-ops-os/bin:$PATH"
    agentops --version
    ```

=== "Windows (PowerShell)"

    ```powershell
    git clone --depth 1 https://github.com/zhongweiv/agent-ops-os.git "$HOME\.agent-ops-os\repo"
    & "$HOME\.agent-ops-os\repo\install.ps1" -Tool antigravity -Lang en -Scope global
    $env:Path = "$HOME\.agent-ops-os\bin;" + $env:Path
    agentops --version
    ```

Replace `antigravity` with `claude`, `codex`, `cursor`, `gemini`, `universal`, or `all`.

!!! tip "Try inside one repository first"
    Pass `--scope project` (or `-Scope project`) to wire rules and standalone bundled scripts into `.agents/` without changing your global setup.

## 2. Initialize a New Repo or Refactor a Legacy One

You can trigger setup in plain English inside your first chat:

- **New project**: `"Initialize this project with AgentOps OS: make this chat Coordinator and spawn Dev."`
- **Legacy project**: `"Audit and refactor this legacy project's chats and roles. Show the dry-run table first and do not delete anything."`

Or run `agentops` directly from the project root:

```sh
# New project (auto-detects project type and picks minimal or engineering preset)
agentops init --project . --lang en --preset auto --with-design --apply

# Legacy project: always preview first, then apply safely (zero permanent deletes)
agentops refactor --project . --lang en
agentops refactor --project . --lang en --apply
```

## 3. Send Your First Zero-Copy Ticket & Run Doctor

```sh
# Create REQ-01, update .local/control-tower.md, and auto-push via agentapi
agentops send --project . --from coordinator --to dev \
  --title "Add retry backoff" --mode commit-push \
  --body "Audit live code and callers first, then add unit tests."

# Confirm what is still open or stale (never guess from chat history)
agentops status --project . --open-only --stale-hours 24

# Audit .gitignore, AGENTS.md budget, cross-zone rule conflicts, and open tickets
agentops doctor --project .
```

See [Multi-Track & Ticket Bus](./multi-track.md) for the full review loop and [CLI Reference](../reference/cli.md) for every flag.
