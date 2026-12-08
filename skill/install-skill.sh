#!/usr/bin/env bash
# Pasang SKILL lyricimage ke agent (bash/macOS/Linux/Git-Bash).  Windows PowerShell: windows/install-skill.ps1
#   ./install-skill.sh <agent> [--global] [--dir PROYEK]    agent: claude antigravity cursor opencode gemini codex all
#   ./install-skill.sh --zip                                 buat lyricimage-skill.zip (claude.ai / ChatGPT / app Gemini)
set -euo pipefail
SRC="$(cd "$(dirname "$0")/lyricimage" && pwd)"; NAME=lyricimage
AGENT="${1:-}"; shift || true; GLOBAL=0; PROJ="$PWD"
while [ $# -gt 0 ]; do case "$1" in --global) GLOBAL=1;; --dir) PROJ="$2"; shift;; esac; shift; done
copy() { local dest="$1/$NAME"; mkdir -p "$1"; rm -rf "$dest"; cp -r "$SRC" "$dest"; echo "OK  $dest"; }
path_for() {
  case "$1" in
    claude)      [ $GLOBAL = 1 ] && echo "$HOME/.claude/skills"          || echo "$PROJ/.claude/skills";;
    antigravity) [ $GLOBAL = 1 ] && echo "$HOME/.gemini/config/skills"   || echo "$PROJ/.agents/skills";;
    cursor)      [ $GLOBAL = 1 ] && echo "$HOME/.cursor/skills"          || echo "$PROJ/.cursor/skills";;
    opencode)    [ $GLOBAL = 1 ] && echo "$HOME/.config/opencode/skills" || echo "$PROJ/.opencode/skills";;
    gemini)      [ $GLOBAL = 1 ] && echo "$HOME/.gemini/skills"          || echo "$PROJ/.gemini/skills";;
    codex)       [ $GLOBAL = 1 ] && echo "$HOME/.codex/skills"           || echo "$PROJ/.codex/skills";;
    *) echo "agent tidak dikenal: $1" >&2; exit 1;;
  esac; }
case "$AGENT" in
  --zip) out="$(cd "$(dirname "$0")" && pwd)/lyricimage-skill.zip"; rm -f "$out"; (cd "$(dirname "$SRC")" && zip -qr "$out" "$NAME"); echo "OK  $out";;
  all) for a in claude antigravity cursor opencode gemini codex; do copy "$(path_for $a)"; done;;
  claude|antigravity|cursor|opencode|gemini|codex) copy "$(path_for "$AGENT")";;
  *) sed -n '2,5p' "$0"; exit 1;;
esac
echo "Pastikan aplikasinya terpasang:  lyricimage doctor"
