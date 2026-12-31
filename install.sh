#!/usr/bin/env sh
set -eu

REPO_URL="${AGENT_OPS_OS_REPO:-https://github.com/zhongweiv/agent-ops-os.git}"
HOME_DIR="${HOME:-$USERPROFILE}"
INSTALL_ROOT="${AGENT_OPS_OS_HOME:-$HOME_DIR/.agent-ops-os}"
REPO_DIR="$INSTALL_ROOT/repo"

MODE="install"
TOOL="antigravity"
LANG_CODE="en"
SCOPE="global"
PROJECT_DIR="$(pwd)"

while [ "$#" -gt 0 ]; do
  case "$1" in
    update) MODE="update" ;;
    --tool) TOOL="$2"; shift ;;
    --lang) LANG_CODE="$2"; shift ;;
    --scope) SCOPE="$2"; shift ;;
    --project) PROJECT_DIR="$2"; shift ;;
    -h|--help)
      echo "Usage: install.sh [update] [--tool antigravity|claude|codex|cursor|gemini|universal|all] [--lang en|zh] [--scope global|project] [--project <dir>]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
  shift
done

mkdir -p "$INSTALL_ROOT"
if [ ! -d "$REPO_DIR/.git" ]; then
  git clone --depth 1 "$REPO_URL" "$REPO_DIR"
elif [ "$MODE" = "update" ] || [ -d "$REPO_DIR/.git" ]; then
  git -C "$REPO_DIR" pull --ff-only
fi

BUILD_TMP="$(mktemp -d)"
trap 'rm -rf "$BUILD_TMP"' EXIT
python3 "$REPO_DIR/scripts/build_adapters.py" --lang "$LANG_CODE" --out "$BUILD_TMP/adapters" --single-lang

copy_tree() {
  src="$1"
  dst="$2"
  mkdir -p "$dst"
  cp -R "$src"/. "$dst"/
}

install_tool() {
  t="$1"
  if [ "$SCOPE" = "global" ]; then
    case "$t" in
      antigravity)
        dest="$HOME_DIR/.gemini/config/plugins/agent-ops-os"
        copy_tree "$BUILD_TMP/adapters/antigravity" "$dest"
        echo "Installed Antigravity plugin -> $dest"
        ;;
      claude)
        copy_tree "$BUILD_TMP/adapters/claude-code/skills" "$HOME_DIR/.claude/skills"
        cp "$BUILD_TMP/adapters/claude-code/CLAUDE.md" "$HOME_DIR/.claude/CLAUDE.agent-ops-os.md"
        echo "Installed Claude Code skills + CLAUDE.agent-ops-os.md -> $HOME_DIR/.claude/"
        ;;
      codex)
        copy_tree "$BUILD_TMP/adapters/codex/skills" "$HOME_DIR/.codex/skills"
        cp "$BUILD_TMP/adapters/codex/AGENTS.md" "$HOME_DIR/.codex/AGENTS.agent-ops-os.md"
        echo "Installed Codex skills + AGENTS.agent-ops-os.md -> $HOME_DIR/.codex/"
        ;;
      gemini)
        copy_tree "$BUILD_TMP/adapters/gemini-cli/skills" "$HOME_DIR/.gemini/skills"
        cp "$BUILD_TMP/adapters/gemini-cli/GEMINI.md" "$HOME_DIR/.gemini/GEMINI.agent-ops-os.md"
        echo "Installed Gemini CLI skills + GEMINI.agent-ops-os.md -> $HOME_DIR/.gemini/"
        ;;
      cursor|universal)
        dest="$PROJECT_DIR/.agents/agent-ops-os"
        copy_tree "$BUILD_TMP/adapters/$t" "$dest"
        echo "Installed $t bundle -> $dest"
        ;;
      *) echo "Unsupported tool: $t" >&2; exit 1 ;;
    esac
  else
    case "$t" in
      antigravity) copy_tree "$BUILD_TMP/adapters/antigravity" "$PROJECT_DIR/.agents/plugins/agent-ops-os" ;;
      claude) copy_tree "$BUILD_TMP/adapters/claude-code" "$PROJECT_DIR/.agents/claude-code" ;;
      codex) copy_tree "$BUILD_TMP/adapters/codex" "$PROJECT_DIR/.agents/codex" ;;
      cursor) copy_tree "$BUILD_TMP/adapters/cursor" "$PROJECT_DIR/.agents/cursor" ;;
      gemini) copy_tree "$BUILD_TMP/adapters/gemini-cli" "$PROJECT_DIR/.agents/gemini-cli" ;;
      universal) copy_tree "$BUILD_TMP/adapters/universal" "$PROJECT_DIR/.agents/universal" ;;
      *) echo "Unsupported tool: $t" >&2; exit 1 ;;
    esac
    echo "Installed $t project bundle into $PROJECT_DIR/.agents/"
  fi
}

if [ "$TOOL" = "all" ]; then
  for item in antigravity claude codex cursor gemini universal; do
    install_tool "$item"
  done
else
  install_tool "$TOOL"
fi

echo "Done. Private project rules and evolution-local.md are untouched."
