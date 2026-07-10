#!/usr/bin/env python3
"""Validate the human-first Trellis Spec and code-to-Spec change contract."""

from __future__ import annotations

import argparse
import fnmatch
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import NamedTuple

SPEC_ROOT = Path(".trellis/spec")
FEATURES = (
    "agent-core",
    "kanban",
    "gateway",
    "desktop",
    "bootstrap-installer",
    "tui",
    "web-dashboard",
    "website",
)
REQUIRED = (
    SPEC_ROOT / "index.md",
    SPEC_ROOT / "features/index.md",
    SPEC_ROOT / "architecture/project-overview.md",
    SPEC_ROOT / "architecture/technology-stack.md",
    SPEC_ROOT / "engineering/shared-transports.md",
    SPEC_ROOT / "engineering/spec-governance.md",
    SPEC_ROOT / "spec-impact.toml",
)
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|PLACEHOLDER)\b|初始项目规范")
LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")


class Area(NamedTuple):
    name: str
    paths: tuple[str, ...]
    specs: tuple[str, ...]


def _git(root: Path, *args: str) -> list[str]:
    proc = subprocess.run(
        ["git", *args], cwd=root, check=True, text=True, capture_output=True
    )
    return [line for line in proc.stdout.splitlines() if line]


def _matches(path: str, pattern: str) -> bool:
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-3].rstrip("/") + "/")
    return fnmatch.fnmatchcase(path, pattern)


def _glob_files(root: Path, pattern: str) -> list[Path]:
    if pattern.endswith("/**"):
        base = root / pattern[:-3].rstrip("/")
        return [path for path in base.rglob("*") if path.is_file()] if base.is_dir() else []
    return [path for path in root.glob(pattern) if path.is_file()]


def load_areas(root: Path) -> list[Area]:
    manifest = root / SPEC_ROOT / "spec-impact.toml"
    data = tomllib.loads(manifest.read_text(encoding="utf-8"))
    areas: list[Area] = []
    names: set[str] = set()
    for raw in data.get("area", []):
        area = Area(raw["name"], tuple(raw["paths"]), tuple(raw["specs"]))
        if area.name in names:
            raise ValueError(f"重复 area: {area.name}")
        if not area.paths or not area.specs:
            raise ValueError(f"area {area.name} 的 paths/specs 不能为空")
        names.add(area.name)
        areas.append(area)
    return areas


def _has_unclosed_mermaid(text: str) -> bool:
    in_mermaid = False
    for line in text.splitlines():
        stripped = line.strip()
        if not in_mermaid and stripped == "```mermaid":
            in_mermaid = True
        elif in_mermaid and stripped == "```":
            in_mermaid = False
    return in_mermaid


def structural_errors(root: Path, *, require_tracked: bool) -> list[str]:
    errors: list[str] = []
    for rel in REQUIRED:
        if not (root / rel).is_file():
            errors.append(f"缺少必需文件: {rel}")
    for feature in FEATURES:
        index = SPEC_ROOT / "features" / feature / "index.md"
        if not (root / index).is_file():
            errors.append(f"功能缺少 index: {index}")

    md_files = sorted((root / SPEC_ROOT).rglob("*.md"))
    for path in md_files:
        rel = path.relative_to(root)
        text = path.read_text(encoding="utf-8")
        prose_without_inline_code = re.sub(r"`[^`]*`", "", text)
        if rel.parts[:3] in {
            (".trellis", "spec", "features"),
            (".trellis", "spec", "architecture"),
            (".trellis", "spec", "engineering"),
        } and PLACEHOLDER.search(prose_without_inline_code):
            errors.append(f"存在占位内容: {rel}")
        if _has_unclosed_mermaid(text):
            errors.append(f"Mermaid fence 未闭合: {rel}")
        for target in LINK.findall(text):
            target = target.strip().split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            if target.startswith(("file://", "/Users/", "/home/")):
                errors.append(f"禁止本机绝对链接: {rel} -> {target}")
                continue
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(root.resolve())
            except ValueError:
                errors.append(f"链接越出仓库: {rel} -> {target}")
                continue
            if not resolved.exists():
                errors.append(f"失效链接: {rel} -> {target}")

    feature_index = (root / SPEC_ROOT / "features/index.md")
    if feature_index.is_file():
        content = feature_index.read_text(encoding="utf-8")
        for feature in FEATURES:
            if f"./{feature}/index.md" not in content:
                errors.append(f"功能地图未链接: {feature}")

    try:
        areas = load_areas(root)
    except (OSError, KeyError, TypeError, ValueError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"spec-impact.toml 无效: {exc}")
        areas = []
    tracked = set(_git(root, "ls-files")) if require_tracked else set()
    for area in areas:
        for pattern in area.specs:
            matches = _glob_files(root, pattern)
            if not matches:
                errors.append(f"area {area.name} 的 spec pattern 无匹配: {pattern}")
            if require_tracked:
                for match in matches:
                    rel = match.relative_to(root).as_posix()
                    if rel not in tracked:
                        errors.append(f"Spec 未被 Git 跟踪: {rel}")
    return errors


def sync_errors(root: Path, changed: list[str]) -> list[str]:
    errors: list[str] = []
    areas = load_areas(root)
    changed_set = set(changed)
    for area in areas:
        sources = [p for p in changed if any(_matches(p, pat) for pat in area.paths)]
        if not sources:
            continue
        specs = [p for p in changed_set if any(_matches(p, pat) for pat in area.specs)]
        if not specs:
            sample = ", ".join(sources[:4])
            expected = ", ".join(area.specs)
            errors.append(f"area {area.name} 源码已变更但 Spec 未同步: {sample}; 期待 {expected}")
    return errors


def changed_files(root: Path, args: argparse.Namespace) -> list[str]:
    if args.staged:
        return _git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMR")
    if args.base:
        head = args.head or "HEAD"
        return _git(root, "diff", "--name-only", "--diff-filter=ACMR", f"{args.base}...{head}")
    return []


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--base")
    parser.add_argument("--head")
    parser.add_argument("--allow-untracked", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.root.resolve()
    errors = structural_errors(root, require_tracked=not args.allow_untracked)
    changed = changed_files(root, args)
    if changed:
        errors.extend(sync_errors(root, changed))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"Spec contract OK ({len(FEATURES)} features, {len(changed)} changed files checked)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
