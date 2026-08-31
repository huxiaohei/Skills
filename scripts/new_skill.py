#!/usr/bin/env python3
"""Scaffold a new skill from templates/skill-template.

Usage:
    python3 scripts/new_skill.py my-skill
    python3 scripts/new_skill.py my-skill --plugin standard-skills
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "skill-template"
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="skill 名，kebab-case")
    ap.add_argument("--plugin", default="standard-skills", help="放进哪个插件")
    args = ap.parse_args()

    if not NAME_RE.match(args.name):
        print(f"名字 {args.name!r} 必须是 kebab-case，例如 code-review", file=sys.stderr)
        return 1

    plugin_dir = ROOT / "plugins" / args.plugin
    if not plugin_dir.is_dir():
        print(f"插件 {args.plugin} 不存在：{plugin_dir}", file=sys.stderr)
        return 1

    dest = plugin_dir / "skills" / args.name
    if dest.exists():
        print(f"已存在：{dest}", file=sys.stderr)
        return 1

    dest.mkdir(parents=True)
    text = (TEMPLATE / "SKILL.md").read_text(encoding="utf-8")
    text = text.replace("skill-name-in-kebab-case", args.name)
    text = text.replace("# Skill 名称", f"# {args.name}")
    (dest / "SKILL.md").write_text(text, encoding="utf-8")
    # references/ scripts/ assets/ 按需自己建，空目录 git 也存不下

    rel = dest.relative_to(ROOT)
    print(f"已创建 {rel}")
    print(f"下一步：编辑 {rel}/SKILL.md 的 description（英文，写清何时触发），"
          f"然后跑 python3 scripts/validate.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
