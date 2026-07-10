"""Tests for the human-first Trellis Spec contract."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[2] / "scripts" / "ci" / "check_spec_sync.py"
_SPEC = importlib.util.spec_from_file_location("check_spec_sync", _PATH)
if _SPEC is None or _SPEC.loader is None:
    raise ImportError("Failed to load check_spec_sync.py")
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _seed(root: Path) -> None:
    links = "\n".join(f"[{name}](./{name}/index.md)" for name in _MOD.FEATURES)
    _write(root, ".trellis/spec/index.md", "[功能](./features/index.md)\n")
    _write(root, ".trellis/spec/features/index.md", links)
    for name in _MOD.FEATURES:
        _write(
            root,
            f".trellis/spec/features/{name}/index.md",
            f"# {name}\n\n```mermaid\nflowchart LR\n A --> B\n```\n",
        )
    for rel in (
        "architecture/project-overview.md",
        "architecture/technology-stack.md",
        "engineering/shared-transports.md",
        "engineering/spec-governance.md",
    ):
        _write(root, f".trellis/spec/{rel}", "# Contract\n")
    areas = "\n".join(
        (
            "[[area]]",
            'name = "agent-core"',
            'paths = ["agent/**"]',
            'specs = [".trellis/spec/features/agent-core/**"]',
        )
    )
    _write(root, ".trellis/spec/spec-impact.toml", "version = 1\n\n" + areas + "\n")


def test_valid_structure(tmp_path: Path) -> None:
    _seed(tmp_path)
    assert _MOD.structural_errors(tmp_path, require_tracked=False) == []


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("missing-link", "失效链接"),
        ("placeholder", "存在占位内容"),
        ("mermaid", "Mermaid fence 未闭合"),
    ],
)
def test_structural_failures(tmp_path: Path, mutation: str, message: str) -> None:
    _seed(tmp_path)
    target = tmp_path / ".trellis/spec/features/agent-core/index.md"
    if mutation == "missing-link":
        target.write_text("[missing](./missing.md)\n", encoding="utf-8")
    elif mutation == "placeholder":
        target.write_text("# TODO\n", encoding="utf-8")
    else:
        target.write_text("```mermaid\nflowchart LR\n A --> B\n", encoding="utf-8")
    errors = _MOD.structural_errors(tmp_path, require_tracked=False)
    assert any(message in error for error in errors)


def test_area_requires_matching_spec_change(tmp_path: Path) -> None:
    _seed(tmp_path)
    errors = _MOD.sync_errors(tmp_path, ["agent/conversation_loop.py"])
    assert errors and "agent-core" in errors[0]
    assert _MOD.sync_errors(
        tmp_path,
        ["agent/conversation_loop.py", ".trellis/spec/features/agent-core/index.md"],
    ) == []

