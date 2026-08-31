#!/usr/bin/env python3
"""Validate the skill collection: marketplace/plugin manifests and every SKILL.md.

Usage:
    python3 scripts/validate.py            # validate everything
    python3 scripts/validate.py --strict   # warnings are treated as errors

Exit code 0 = ok, 1 = errors found. No third-party dependencies.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DESC_MAX = 1024
DESC_MIN = 40
BODY_MAX_LINES = 500
ALLOWED_SKILL_CHILDREN = {"references", "scripts", "assets", "evals"}

errors: list[str] = []
warnings: list[str] = []


def err(where: Path | str, msg: str) -> None:
    errors.append(f"{rel(where)}: {msg}")


def warn(where: Path | str, msg: str) -> None:
    warnings.append(f"{rel(where)}: {msg}")


def rel(p: Path | str) -> str:
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except (ValueError, OSError):
        return str(p)


def load_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        err(path, "文件不存在")
    except json.JSONDecodeError as e:
        err(path, f"JSON 解析失败: {e}")
    return None


def parse_frontmatter(text: str, path: Path) -> tuple[dict, int] | None:
    """Minimal YAML frontmatter parser: flat `key: value` pairs only."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        err(path, "缺少 YAML frontmatter（第一行必须是 ---）")
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        err(path, "frontmatter 没有闭合的 ---")
        return None

    data: dict[str, str] = {}
    key = None
    for raw in lines[1:end]:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0] in " \t" and key:  # folded continuation line
            data[key] = f"{data[key]} {raw.strip()}".strip()
            continue
        if ":" not in raw:
            err(path, f"frontmatter 无法解析的行: {raw!r}")
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        data[key] = value.strip().strip('"').strip("'")
    return data, end


def check_skill(skill_dir: Path, plugin_name: str) -> str | None:
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        err(skill_dir, "缺少 SKILL.md")
        return None

    if not NAME_RE.match(skill_dir.name):
        err(skill_dir, f"目录名 {skill_dir.name!r} 不是 kebab-case")

    for child in skill_dir.iterdir():
        if child.name.startswith(".") or child.name == "SKILL.md":
            continue
        if child.is_dir() and child.name not in ALLOWED_SKILL_CHILDREN:
            warn(child, f"非约定目录（约定内的是 {sorted(ALLOWED_SKILL_CHILDREN)}）")
        elif child.is_file() and child.suffix.lower() not in {".md", ".txt"}:
            warn(child, "散落在 skill 根目录的文件，建议放进 scripts/ 或 assets/")

    text = skill_md.read_text(encoding="utf-8")
    parsed = parse_frontmatter(text, skill_md)
    if parsed is None:
        return None
    fm, end = parsed

    name = fm.get("name", "")
    if not name:
        err(skill_md, "frontmatter 缺少 name")
    else:
        if not NAME_RE.match(name):
            err(skill_md, f"name {name!r} 必须是 kebab-case（小写字母/数字/连字符）")
        if not 2 <= len(name) <= 64:
            err(skill_md, f"name 长度 {len(name)} 超出 2–64")
        if name != skill_dir.name:
            err(skill_md, f"name {name!r} 与目录名 {skill_dir.name!r} 不一致")

    desc = fm.get("description", "")
    if not desc:
        err(skill_md, "frontmatter 缺少 description —— 这是唯一的触发依据")
    else:
        if len(desc) > DESC_MAX:
            err(skill_md, f"description 长度 {len(desc)} 超过 {DESC_MAX}")
        if len(desc) < DESC_MIN:
            warn(skill_md, f"description 只有 {len(desc)} 字符，太短不足以稳定触发")
        cjk = len(re.findall(r"[\u4e00-\u9fff]", desc))
        if not re.search(r"[A-Za-z]", desc):
            err(skill_md, "description 必须以英文书写（正文才用中文）")
        elif cjk / max(len(desc), 1) > 0.25:
            err(skill_md, "description 中文占比过高；主体写英文，中文只用于引用触发短语")
        if not re.search(r"\b(use|when|trigger|whenever|invoke)\b", desc, re.I):
            warn(skill_md, "description 里没有「何时使用」的说明，容易漏触发")

    body = text.splitlines()[end + 1:]
    if len([ln for ln in body if ln.strip()]) < 5:
        err(skill_md, "正文基本为空")
    if len(body) > BODY_MAX_LINES:
        warn(skill_md, f"正文 {len(body)} 行，超过 {BODY_MAX_LINES} 行；建议拆到 references/")
    if "skill-name-in-kebab-case" in text or "TODO" in text:
        warn(skill_md, "仍残留模板占位内容（skill-name-in-kebab-case / TODO）")

    for link in re.findall(r"`(references/[^`]+|scripts/[^`]+|assets/[^`]+)`", text):
        if not (skill_dir / link).exists():
            warn(skill_md, f"正文引用了不存在的文件: {link}")

    return name


def check_plugin(plugin_dir: Path) -> str | None:
    manifest = plugin_dir / ".claude-plugin" / "plugin.json"
    data = load_json(manifest)
    if data is None:
        return None

    name = data.get("name")
    if not name:
        err(manifest, "缺少 name")
    elif not NAME_RE.match(name):
        err(manifest, f"name {name!r} 不是 kebab-case")
    elif name != plugin_dir.name:
        err(manifest, f"name {name!r} 与目录名 {plugin_dir.name!r} 不一致")
    if not data.get("description"):
        warn(manifest, "建议补上 description")
    if not data.get("version"):
        warn(manifest, "建议补上 version")

    skills_dir = plugin_dir / "skills"
    if not skills_dir.is_dir():
        warn(plugin_dir, "没有 skills/ 目录")
        return name

    seen: dict[str, Path] = {}
    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        skill_name = check_skill(skill_dir, plugin_dir.name)
        if skill_name:
            if skill_name in seen:
                err(skill_dir, f"skill 名 {skill_name!r} 与 {rel(seen[skill_name])} 重复")
            seen[skill_name] = skill_dir
    if not seen:
        warn(skills_dir, "目录下没有任何 skill")
    return name


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="把 warning 也当成错误")
    args = ap.parse_args()

    market_path = ROOT / ".claude-plugin" / "marketplace.json"
    market = load_json(market_path)

    plugins_root = ROOT / "plugins"
    on_disk: dict[str, Path] = {}
    if plugins_root.is_dir():
        for plugin_dir in sorted(p for p in plugins_root.iterdir() if p.is_dir()):
            name = check_plugin(plugin_dir)
            if name:
                on_disk[name] = plugin_dir
    else:
        err(plugins_root, "缺少 plugins/ 目录")

    if market is not None:
        if not market.get("name"):
            err(market_path, "缺少 name")
        elif not NAME_RE.match(market["name"]):
            err(market_path, f"name {market['name']!r} 不是 kebab-case")
        owner = market.get("owner")
        if not isinstance(owner, dict) or not owner.get("name"):
            err(market_path, "owner 必须是含 name 的对象")

        entries = market.get("plugins")
        if not isinstance(entries, list) or not entries:
            err(market_path, "plugins 必须是非空数组")
            entries = []

        listed = set()
        for entry in entries:
            if not isinstance(entry, dict):
                err(market_path, f"plugins 条目不是对象: {entry!r}")
                continue
            name = entry.get("name")
            source = entry.get("source")
            if not name or not source:
                err(market_path, f"plugins 条目缺少 name 或 source: {entry!r}")
                continue
            listed.add(name)
            if isinstance(source, str) and source.startswith("./"):
                target = ROOT / source[2:]
                if not target.is_dir():
                    err(market_path, f"{name}: source 指向的目录不存在 {source}")
                elif target.name != name:
                    warn(market_path, f"{name}: source 目录名与 name 不一致")

        for name in on_disk:
            if name not in listed:
                err(market_path, f"插件 {name} 存在于 plugins/ 但没登记进 marketplace.json")
        for name in listed:
            if name not in on_disk:
                err(market_path, f"marketplace.json 登记了 {name}，但 plugins/ 下找不到")

    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")

    total_skills = sum(
        1 for p in plugins_root.glob("*/skills/*/SKILL.md")
    ) if plugins_root.is_dir() else 0
    print(f"\n检查完成：{len(on_disk)} 个插件，{total_skills} 个 skill，"
          f"{len(errors)} 个错误，{len(warnings)} 个警告。")

    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
