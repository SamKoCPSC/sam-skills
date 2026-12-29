#!/usr/bin/env python3
"""Validate sam-skills plugin manifest, skill frontmatter, links, and cross-skill refs."""

from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
PLUGIN_MANIFEST = ROOT / "plugin.json"

ALLOWED_PLUGIN_FIELDS = {"name", "author", "homepage", "repository", "disabled"}
KEBAB_CASE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
PREFIXED_SKILL_REF_RE = re.compile(r"(?:\*\*|`)((?:fd|3d)-[a-z0-9-]+)(?:\*\*|`)")
EXPLICIT_SKILL_REF_RE = re.compile(r"(?:\*\*|`)([a-z0-9]+(?:-[a-z0-9]+)*)(?:\*\*|`)\s+skill\b")
MAX_RECOMMENDED_LINES = 200


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None

    data: dict[str, str] = {}
    i = 1
    while i < end_idx:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line:
            i += 1
            continue
        key, raw_val = line.split(":", 1)
        key = key.strip()
        val = raw_val.strip()

        if val in {">", ">-", "|", "|-"}:
            block_lines: list[str] = []
            i += 1
            while i < end_idx and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                block_lines.append(lines[i].strip())
                i += 1
            data[key] = " ".join(part for part in block_lines if part).strip()
            continue

        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        data[key] = val
        i += 1

    return data


def strip_fenced_code(text: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def check_links(md_path: Path, boundary_dir: Path, errors: list[str]) -> None:
    content = strip_fenced_code(md_path.read_text(encoding="utf-8"))
    for target in MD_LINK_RE.findall(content):
        target = target.strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        rel_path = target.split("#", 1)[0]
        if not rel_path:
            continue
        resolved = (md_path.parent / rel_path).resolve()
        if not resolved.exists():
            errors.append(f"{md_path.relative_to(ROOT)}: broken relative link -> {target}")
            continue
        try:
            resolved.relative_to(boundary_dir.resolve())
        except ValueError:
            errors.append(
                f"{md_path.relative_to(ROOT)}: link escapes {boundary_dir.relative_to(ROOT)} "
                f"(hurts standalone portability) -> {target}"
            )


def check_cross_skill_refs(md_path: Path, valid_skills: set[str], errors: list[str]) -> int:
    content = strip_fenced_code(md_path.read_text(encoding="utf-8"))
    referenced: set[str] = set()
    referenced.update(PREFIXED_SKILL_REF_RE.findall(content))
    referenced.update(EXPLICIT_SKILL_REF_RE.findall(content))
    for ref in sorted(referenced):
        if ref not in valid_skills:
            errors.append(f"{md_path.relative_to(ROOT)}: unknown skill reference -> '{ref}'")
    return len(referenced)


def check_python_scripts(skill_dir: Path, errors: list[str]) -> list[str]:
    scripts: list[str] = []
    for py_file in sorted(skill_dir.rglob("*.py")):
        rel = py_file.relative_to(skill_dir).as_posix()
        scripts.append(rel)
        try:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except SyntaxError as exc:
            errors.append(f"{py_file.relative_to(ROOT)}: syntax error at line {exc.lineno}: {exc.msg}")
    return scripts


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    if not PLUGIN_MANIFEST.exists():
        errors.append("Missing plugin.json at repository root")
    else:
        try:
            manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
            if not isinstance(manifest, dict):
                errors.append("plugin.json must be a JSON object")
            else:
                unknown = set(manifest.keys()) - ALLOWED_PLUGIN_FIELDS
                if unknown:
                    errors.append(f"plugin.json has unsupported fields: {sorted(unknown)}")
                if not manifest.get("name"):
                    errors.append("plugin.json must specify a non-empty 'name'")
        except json.JSONDecodeError as exc:
            errors.append(f"plugin.json is invalid JSON: {exc}")

    readme = ROOT / "README.md"
    if readme.exists():
        check_links(readme, ROOT, errors)

    if not SKILLS_DIR.is_dir():
        errors.append("Missing skills/ directory")
        skill_dirs: list[Path] = []
    else:
        skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))

    if not skill_dirs:
        errors.append("No skill directories found under skills/")

    seen_names: set[str] = set()
    summary_rows: list[str] = []
    skill_md_files: list[Path] = []
    total_scripts = 0

    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
            continue

        text = skill_md.read_text(encoding="utf-8")
        line_count = len(text.splitlines())
        fm = parse_frontmatter(text)
        if fm is None:
            errors.append(f"{skill_md.relative_to(ROOT)}: missing or malformed YAML frontmatter")
            continue

        name = fm.get("name", "")
        description = fm.get("description", "")

        if not name:
            errors.append(f"{skill_md.relative_to(ROOT)}: frontmatter missing 'name'")
        else:
            if name != skill_dir.name:
                errors.append(
                    f"{skill_md.relative_to(ROOT)}: frontmatter name '{name}' does not match directory '{skill_dir.name}'"
                )
            if not KEBAB_CASE_RE.match(name):
                errors.append(f"{skill_md.relative_to(ROOT)}: skill name '{name}' must be lowercase kebab-case")

        if name in seen_names:
            errors.append(f"Duplicate skill name: '{name}'")
        elif name:
            seen_names.add(name)

        if not description or len(description) < 20:
            errors.append(f"{skill_md.relative_to(ROOT)}: frontmatter 'description' is missing or too short")

        if line_count > MAX_RECOMMENDED_LINES:
            warnings.append(
                f"{skill_md.relative_to(ROOT)}: {line_count} lines (recommended <= {MAX_RECOMMENDED_LINES} for progressive disclosure)"
            )

        for md_file in skill_dir.rglob("*.md"):
            check_links(md_file, skill_dir, errors)
            skill_md_files.append(md_file)

        scripts = check_python_scripts(skill_dir, errors)
        total_scripts += len(scripts)

        refs = sorted(p.relative_to(skill_dir).as_posix() for p in skill_dir.rglob("*.md") if p != skill_md)
        extras: list[str] = []
        if refs:
            extras.append(f"refs: {', '.join(refs)}")
        if scripts:
            extras.append(f"scripts: {', '.join(scripts)}")
        extra_note = f", {'; '.join(extras)}" if extras else ""
        summary_rows.append(f"  - {name} ({line_count} lines{extra_note})")

    total_cross_refs = 0
    for md_file in skill_md_files:
        total_cross_refs += check_cross_skill_refs(md_file, seen_names, errors)
    if readme.exists():
        total_cross_refs += check_cross_skill_refs(readme, seen_names, errors)

    print(
        f"Validated {len(skill_dirs)} skills, {total_cross_refs} cross-skill references, "
        f"and {total_scripts} bundled scripts in {ROOT.name}:"
    )
    for row in summary_rows:
        print(row)

    if warnings:
        print("\nWarnings:")
        for warning in warnings:
            print(f"  WARN: {warning}")

    if errors:
        print("\nErrors:")
        for error in errors:
            print(f"  FAIL: {error}")
        return 1

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
