#!/usr/bin/env sh
set -eu

REPO_URL="${AGENT_OPS_OS_REPO:-https://github.com/zhongweiv/agent-ops-os.git}"
HOME_DIR="${HOME:-$USERPROFILE}"
INSTALL_ROOT="${AGENT_OPS_OS_HOME:-$HOME_DIR/.agent-ops-os}"
REPO_DIR="$INSTALL_ROOT/repo"
SOURCE_REPO=""

MODE="install"
TOOL="antigravity"
LANG_CODE="en"
SCOPE="global"
PROJECT_DIR="$(pwd)"
WITH_EVOLUTION="0"
EVOLUTION_CLIENT="auto"
EVOLUTION_TZ="UTC"
PURGE="0"

while [ "$#" -gt 0 ]; do
  case "$1" in
    update) MODE="update" ;;
    uninstall) MODE="uninstall" ;;
    --tool) TOOL="$2"; shift ;;
    --lang) LANG_CODE="$2"; shift ;;
    --scope) SCOPE="$2"; shift ;;
    --project) PROJECT_DIR="$2"; shift ;;
    --source-repo) SOURCE_REPO="$2"; shift ;;
    --with-evolution) WITH_EVOLUTION="1" ;;
    --evolution-client) EVOLUTION_CLIENT="$2"; shift ;;
    --tz) EVOLUTION_TZ="$2"; shift ;;
    --purge) PURGE="1" ;;
    -h|--help)
      echo "Usage: install.sh [install|update|uninstall] [--tool antigravity|claude|codex|cursor|gemini|universal|all] [--lang en|zh] [--scope global|project] [--project <dir>] [--source-repo <dir>] [--with-evolution] [--evolution-client auto|antigravity|windows-task|macos-launchd|linux-cron] [--tz <IANA>] [--purge]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
  shift
done

if command -v python3 >/dev/null 2>&1; then
  PY_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PY_BIN="python"
else
  echo "Python 3 is required." >&2
  exit 1
fi

if [ -n "$SOURCE_REPO" ]; then
  REPO_DIR="$(cd "$SOURCE_REPO" && pwd)"
fi

if [ "$MODE" = "uninstall" ]; then
  if [ "$PURGE" = "1" ]; then
    AGENT_OPS_OS_HOME="$INSTALL_ROOT" "$PY_BIN" "$REPO_DIR/scripts/install_helper.py" \
      --action uninstall --tool "$TOOL" --scope "$SCOPE" --home-dir "$HOME_DIR" --project-dir "$PROJECT_DIR" --purge-home
  else
    AGENT_OPS_OS_HOME="$INSTALL_ROOT" "$PY_BIN" "$REPO_DIR/scripts/install_helper.py" \
      --action uninstall --tool "$TOOL" --scope "$SCOPE" --home-dir "$HOME_DIR" --project-dir "$PROJECT_DIR"
  fi
  exit 0
fi

mkdir -p "$INSTALL_ROOT"
if [ -z "$SOURCE_REPO" ]; then
  if [ ! -d "$REPO_DIR/.git" ]; then
    git clone --depth 1 "$REPO_URL" "$REPO_DIR"
  elif [ "$MODE" = "update" ] || [ -d "$REPO_DIR/.git" ]; then
    git -C "$REPO_DIR" pull --ff-only
  fi
fi

BUILD_TMP="$(mktemp -d)"
trap 'rm -rf "$BUILD_TMP"' EXIT
"$PY_BIN" "$REPO_DIR/scripts/build_adapters.py" --lang "$LANG_CODE" --out "$BUILD_TMP/adapters" --single-lang
AGENT_OPS_OS_HOME="$INSTALL_ROOT" "$PY_BIN" "$REPO_DIR/scripts/install_helper.py" \
  --action install \
  --tool "$TOOL" \
  --scope "$SCOPE" \
  --adapters-dir "$BUILD_TMP/adapters" \
  --repo-dir "$REPO_DIR" \
  --home-dir "$HOME_DIR" \
  --project-dir "$PROJECT_DIR"

AGENT_OPS_OS_HOME="$INSTALL_ROOT" "$PY_BIN" "$REPO_DIR/scripts/mine_evolution.py" --init-profile

if [ "$WITH_EVOLUTION" = "1" ]; then
  evo_target="$EVOLUTION_CLIENT"
  if [ "$evo_target" = "auto" ]; then
    if [ "$TOOL" = "antigravity" ]; then
      evo_target="antigravity"
    elif [ "$(uname -s)" = "Darwin" ]; then
      evo_target="macos-launchd"
    else
      evo_target="linux-cron"
    fi
  fi
  AGENT_OPS_OS_HOME="$INSTALL_ROOT" "$PY_BIN" "$REPO_DIR/scripts/setup_evolution.py" \
    --client "$evo_target" --lang "$LANG_CODE" --tz "$EVOLUTION_TZ"
fi

echo "Done. Existing user rules, profile.json, personal-rules.md, and evolution-local.md are untouched."
if [ "$SCOPE" = "global" ]; then
  echo "CLI installed at: $INSTALL_ROOT/bin/agentops"
  echo "Add to PATH: export PATH=\"$INSTALL_ROOT/bin:\$PATH\""
fi
