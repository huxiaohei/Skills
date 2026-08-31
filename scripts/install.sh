#!/usr/bin/env bash
# 把本仓库的 skill 软链到 ~/.claude/skills，改完源码立刻生效，不用重装。
#
#   bash scripts/install.sh                 # 安装全部
#   bash scripts/install.sh my-skill        # 只装指定的 skill
#   bash scripts/install.sh --list          # 看看有哪些
#   bash scripts/install.sh --uninstall     # 移除本仓库装过的软链
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"

list_skills() {
  find "$REPO_ROOT/plugins" -mindepth 3 -maxdepth 3 -type d -path '*/skills/*' | sort
}

case "${1:-}" in
  --list)
    list_skills | while read -r d; do echo "  $(basename "$d")  ($(dirname "$(dirname "$d")" | xargs basename))"; done
    exit 0
    ;;
  --uninstall)
    removed=0
    for link in "$TARGET_DIR"/*; do
      [ -L "$link" ] || continue
      case "$(readlink "$link")" in
        "$REPO_ROOT"/*) rm "$link"; echo "移除 $(basename "$link")"; removed=$((removed+1));;
      esac
    done
    echo "已移除 $removed 个软链。"
    exit 0
    ;;
esac

only="${1:-}"
mkdir -p "$TARGET_DIR"
count=0
while read -r skill_dir; do
  name="$(basename "$skill_dir")"
  [ -n "$only" ] && [ "$name" != "$only" ] && continue
  [ -f "$skill_dir/SKILL.md" ] || continue
  dest="$TARGET_DIR/$name"
  if [ -e "$dest" ] && [ ! -L "$dest" ]; then
    echo "跳过 $name：$dest 已存在且不是软链，先手动处理。" >&2
    continue
  fi
  ln -sfn "$skill_dir" "$dest"
  echo "链接 $name -> $dest"
  count=$((count+1))
done < <(list_skills)

if [ "$count" -eq 0 ]; then
  echo "没有安装任何 skill${only:+（找不到 $only）}。" >&2
  exit 1
fi
echo
echo "共 $count 个。新开一个 Claude Code 会话即可生效，用 /skills 确认。"
