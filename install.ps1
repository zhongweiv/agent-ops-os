param(
  [ValidateSet("install", "update")]
  [string]$Action = "install",
  [ValidateSet("antigravity", "claude", "codex", "cursor", "gemini", "universal", "all")]
  [string]$Tool = "antigravity",
  [ValidateSet("en", "zh")]
  [string]$Lang = "en",
  [ValidateSet("global", "project")]
  [string]$Scope = "global",
  [string]$ProjectDir = (Get-Location).Path,
  [string]$SourceRepo = "",
  [switch]$WithEvolution,
  [ValidateSet("auto", "antigravity", "windows-task", "macos-launchd", "linux-cron")]
  [string]$EvolutionClient = "auto",
  [string]$Timezone = "UTC"
)

$ErrorActionPreference = "Stop"

$RepoUrl = "https://github.com/zhongweiv/agent-ops-os.git"
$InstallRoot = if ($env:AGENT_OPS_OS_HOME) { $env:AGENT_OPS_OS_HOME } else { Join-Path $HOME ".agent-ops-os" }
$RepoDir = if ($SourceRepo) { (Resolve-Path $SourceRepo).Path } else { Join-Path $InstallRoot "repo" }

if (-not $SourceRepo) {
  New-Item -ItemType Directory -Force -Path $InstallRoot | Out-Null
  if (-not (Test-Path (Join-Path $RepoDir ".git"))) {
    git clone --depth 1 $RepoUrl $RepoDir
  } else {
    git -C $RepoDir pull --ff-only
  }
}

$BuildTmp = Join-Path ([System.IO.Path]::GetTempPath()) ("agent-ops-os-" + [System.Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force -Path $BuildTmp | Out-Null
try {
  python (Join-Path $RepoDir "scripts\build_adapters.py") --lang $Lang --out (Join-Path $BuildTmp "adapters") --single-lang | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "build_adapters.py failed" }

  function Copy-DirContents([string]$Src, [string]$Dst) {
    New-Item -ItemType Directory -Force -Path $Dst | Out-Null
    Copy-Item -Path (Join-Path $Src "*") -Destination $Dst -Recurse -Force
  }

  function Install-One([string]$Target) {
    if ($Scope -eq "global") {
      switch ($Target) {
        "antigravity" {
          $dest = Join-Path $HOME ".gemini\config\plugins\agent-ops-os"
          Copy-DirContents (Join-Path $BuildTmp "adapters\antigravity") $dest
          Write-Host "Installed Antigravity plugin -> $dest"
        }
        "claude" {
          Copy-DirContents (Join-Path $BuildTmp "adapters\claude-code\skills") (Join-Path $HOME ".claude\skills")
          Copy-Item (Join-Path $BuildTmp "adapters\claude-code\CLAUDE.md") (Join-Path $HOME ".claude\CLAUDE.agent-ops-os.md") -Force
          Write-Host "Installed Claude Code skills + CLAUDE.agent-ops-os.md"
        }
        "codex" {
          Copy-DirContents (Join-Path $BuildTmp "adapters\codex\skills") (Join-Path $HOME ".codex\skills")
          Copy-Item (Join-Path $BuildTmp "adapters\codex\AGENTS.md") (Join-Path $HOME ".codex\AGENTS.agent-ops-os.md") -Force
          Write-Host "Installed Codex skills + AGENTS.agent-ops-os.md"
        }
        "gemini" {
          Copy-DirContents (Join-Path $BuildTmp "adapters\gemini-cli\skills") (Join-Path $HOME ".gemini\skills")
          Copy-Item (Join-Path $BuildTmp "adapters\gemini-cli\GEMINI.md") (Join-Path $HOME ".gemini\GEMINI.agent-ops-os.md") -Force
          Write-Host "Installed Gemini CLI skills + GEMINI.agent-ops-os.md"
        }
        default {
          $dest = Join-Path $ProjectDir (".agents\" + $Target)
          Copy-DirContents (Join-Path $BuildTmp "adapters\$Target") $dest
          Write-Host "Installed $Target bundle -> $dest"
        }
      }
    } else {
      $folderMap = @{
        antigravity = "plugins\agent-ops-os"
        claude      = "claude-code"
        codex       = "codex"
        cursor      = "cursor"
        gemini      = "gemini-cli"
        universal   = "universal"
      }
      $adapterMap = @{
        antigravity = "antigravity"
        claude      = "claude-code"
        codex       = "codex"
        cursor      = "cursor"
        gemini      = "gemini-cli"
        universal   = "universal"
      }
      $dest = Join-Path $ProjectDir (".agents\" + $folderMap[$Target])
      Copy-DirContents (Join-Path $BuildTmp ("adapters\" + $adapterMap[$Target])) $dest
      Write-Host "Installed $Target project bundle -> $dest"
    }
  }

  $targets = if ($Tool -eq "all") { @("antigravity", "claude", "codex", "cursor", "gemini", "universal") } else { @($Tool) }
  foreach ($t in $targets) { Install-One $t }

  # Non-destructively initialize personal self-evolution profile & local overlays.
  $prevHome = $env:AGENT_OPS_OS_HOME
  $env:AGENT_OPS_OS_HOME = $InstallRoot
  try {
    python (Join-Path $RepoDir "scripts\mine_evolution.py") --init-profile
    if ($LASTEXITCODE -ne 0) { throw "mine_evolution.py --init-profile failed" }

    if ($WithEvolution) {
      $evoTarget = if ($EvolutionClient -ne "auto") {
        $EvolutionClient
      } elseif ($Tool -eq "antigravity") {
        "antigravity"
      } else {
        "windows-task"
      }
      python (Join-Path $RepoDir "scripts\setup_evolution.py") --client $evoTarget --lang $Lang --tz $Timezone
      if ($LASTEXITCODE -ne 0) { throw "setup_evolution.py failed" }
    }
  } finally {
    $env:AGENT_OPS_OS_HOME = $prevHome
  }

  Write-Host "Done. Private project rules, profile.json, personal-rules.md, and evolution-local.md are untouched."
} finally {
  if (Test-Path $BuildTmp) { Remove-Item -Recurse -Force $BuildTmp }
}
