param(
  [ValidateSet("install", "update", "uninstall")]
  [string]$Action = "install",
  [ValidateSet("antigravity", "claude", "codex", "cursor", "gemini", "universal", "all")]
  [string]$Tool = "antigravity",
  [ValidateSet("en", "zh")]
  [string]$Lang = "en",
  [ValidateSet("global", "project")]
  [string]$Scope = "global",
  [string]$ProjectDir = (Get-Location).Path,
  [string]$HomeDir = $HOME,
  [string]$SourceRepo = "",
  [switch]$WithEvolution,
  [ValidateSet("auto", "antigravity", "windows-task", "macos-launchd", "linux-cron")]
  [string]$EvolutionClient = "auto",
  [string]$Timezone = "UTC",
  [switch]$AddToPath,
  [switch]$Purge
)

$ErrorActionPreference = "Stop"

$RepoUrl = if ($env:AGENT_OPS_OS_REPO) { $env:AGENT_OPS_OS_REPO } else { "https://github.com/zhongweiv/agent-ops-os.git" }
$InstallRoot = if ($env:AGENT_OPS_OS_HOME) { $env:AGENT_OPS_OS_HOME } else { Join-Path $HomeDir ".agent-ops-os" }
$RepoDir = if ($SourceRepo) { (Resolve-Path $SourceRepo).Path } else { Join-Path $InstallRoot "repo" }

if ($Action -eq "uninstall") {
  $prevHome = $env:AGENT_OPS_OS_HOME
  $env:AGENT_OPS_OS_HOME = $InstallRoot
  try {
    $uArgs = @((Join-Path $RepoDir "scripts\install_helper.py"), "--action", "uninstall", "--tool", $Tool, "--scope", $Scope, "--home-dir", $HomeDir, "--project-dir", $ProjectDir)
    if ($Purge) { $uArgs += "--purge-home" }
    python @uArgs
    if ($LASTEXITCODE -ne 0) { throw "install_helper.py uninstall failed" }
  } finally {
    $env:AGENT_OPS_OS_HOME = $prevHome
  }
  return
}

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

  $prevHome = $env:AGENT_OPS_OS_HOME
  $env:AGENT_OPS_OS_HOME = $InstallRoot
  try {
    python (Join-Path $RepoDir "scripts\install_helper.py") `
      --action install `
      --tool $Tool `
      --scope $Scope `
      --adapters-dir (Join-Path $BuildTmp "adapters") `
      --repo-dir $RepoDir `
      --home-dir $HomeDir `
      --project-dir $ProjectDir
    if ($LASTEXITCODE -ne 0) { throw "install_helper.py failed" }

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

  Write-Host "Done. Existing user rules, profile.json, personal-rules.md, and evolution-local.md are untouched."
  if ($Scope -eq "global") {
    $BinDir = Join-Path $InstallRoot "bin"
    Write-Host "CLI installed at: $BinDir\agentops.cmd"
    if ($AddToPath) {
      $curUserPath = [Environment]::GetEnvironmentVariable("Path", "User")
      if (-not $curUserPath) { $curUserPath = "" }
      $parts = $curUserPath -split ";" | Where-Object { $_ }
      if ($parts -notcontains $BinDir) {
        [Environment]::SetEnvironmentVariable("Path", (($parts + $BinDir) -join ";"), "User")
        Write-Host "Added $BinDir to User PATH."
      } else {
        Write-Host "$BinDir is already in User PATH."
      }
    } else {
      Write-Host "Add to PATH (PowerShell): `$env:Path = '$BinDir;' + `$env:Path (or pass -AddToPath to persist in User PATH)"
    }
  }
} finally {
  if (Test-Path $BuildTmp) { Remove-Item -Recurse -Force $BuildTmp }
}
