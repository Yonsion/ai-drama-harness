#!/usr/bin/env bash
# 把 skills 安装到指定 harness 的 skills 目录（默认软链接，git pull 即更新）。
# 用法: ./install.sh <claude|codex|antigravity|gemini|agents|custom> [目标目录] [--copy]
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_NAME="${1:-}"; shift || true
MODE=link; CUSTOM_DIR=""
for a in "$@"; do
  if [ "$a" = "--copy" ]; then MODE=copy; else CUSTOM_DIR="$a"; fi
done

case "$TARGET_NAME" in
  claude)      DEST="$HOME/.claude/skills" ;;
  codex)       DEST="$HOME/.codex/skills" ;;
  antigravity) DEST="$HOME/.gemini/antigravity/skills" ;;
  gemini)      DEST="$HOME/.gemini/skills" ;;
  agents)      DEST="$HOME/.agents/skills" ;;
  custom)      DEST="${CUSTOM_DIR:?custom 需要指定目标目录}" ;;
  *) echo "用法: $0 <claude|codex|antigravity|gemini|agents|custom> [目标目录] [--copy]"; exit 1 ;;
esac

mkdir -p "$DEST"
for d in "$REPO"/skills/*/; do
  name="$(basename "$d")"
  rm -rf "${DEST:?}/$name"
  if [ "$MODE" = copy ]; then cp -r "$d" "$DEST/$name"; else ln -s "${d%/}" "$DEST/$name"; fi
done
echo "已安装 $(ls "$REPO"/skills | wc -l) 个 skills 到 $DEST ($MODE)"
echo
echo "还需要："
echo "  export AI_DRAMA_HOME=\"$REPO\""
echo "  export DASHSCOPE_API_KEY=sk-...        # 勿写入仓库"
echo "  python3 \"\$AI_DRAMA_HOME/scripts/project_init.py\" <项目名> --novel <小说.txt>"
