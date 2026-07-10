from __future__ import annotations

from pathlib import Path

import pytest

from hermes_cli import kanban_workers as kw
from hermes_cli import profiles as profiles_mod


LOCAL_WORKER_ROUTE_CASES = ("hermes", "codex", "pi")


@pytest.fixture
def profile_home(tmp_path, monkeypatch):
    home = tmp_path / ".hermes"
    home.mkdir()
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    return home


def _profile(home: Path, name: str) -> Path:
    profile_dir = home / "profiles" / name
    profile_dir.mkdir(parents=True)
    return profile_dir


def _executable(path: Path) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n", encoding="utf-8")
    path.chmod(0o755)
    return str(path)


def test_profile_assignee_resolves_to_hermes(profile_home):
    _profile(profile_home, "backend")

    route = kw.resolve_worker_route("backend", {"kanban": {}})

    assert route.profile == "backend"
    assert route.worker == "hermes"
    assert route.adapter == "hermes"
    assert route.route_source == "profile_default"
    assert route.spawn_mode == "auto"
    assert route.spawnable is True


def test_legacy_kanban_lanes_do_not_override_profile_policy(profile_home):
    profile_dir = _profile(profile_home, "backend")
    profiles_mod.write_profile_meta(
        profile_dir,
        agent_adapter_policy={"primary_agent_adapter": "hermes"},
    )
    _profile(profile_home, "code-engineer")

    route = kw.resolve_worker_route(
        "backend",
        {
            "kanban": {
                "lanes": {
                    "backend": {
                        "profile": "code-engineer",
                        "agent_adapter": "codex",
                        "spawn_mode": "auto",
                    }
                }
            }
        },
    )

    assert route.profile == "backend"
    assert route.worker == "hermes"
    assert route.to_dict()["agent_adapter"] == "hermes"
    assert route.route_source == "profile_config"
    assert route.spawnable is True


def test_profile_agent_adapter_policy_resolves_before_legacy(profile_home):
    profile_dir = _profile(profile_home, "backend")
    profiles_mod.write_profile_meta(
        profile_dir,
        agent_adapter_policy={"primary_agent_adapter": "codex"},
    )

    route = kw.resolve_worker_route("backend", {"kanban": {}})

    assert route.profile == "backend"
    assert route.worker == "codex"
    assert route.route_source == "profile_config"
    assert route.spawn_mode == "auto"
    assert route.spawnable is False
    assert "disabled" in route.reason


def test_profile_legacy_worker_policy_resolves_before_legacy(profile_home):
    profile_dir = _profile(profile_home, "backend")
    (profile_dir / "profile.yaml").write_text(
        "worker_policy:\n"
        "  primary_worker: pi\n",
        encoding="utf-8",
    )

    route = kw.resolve_worker_route("backend", {"kanban": {}})

    assert route.profile == "backend"
    assert route.worker == "pi"
    assert route.route_source == "profile_policy_legacy"


def test_unknown_assignee_is_nonspawnable(profile_home):
    route = kw.resolve_worker_route("missing", {"kanban": {}})

    assert route.route_source == "unresolved"
    assert route.spawnable is False
    assert route.reason == "unknown profile missing"


def test_agent_adapters_include_availability(profile_home):
    adapters = {a["id"]: a for a in kw.agent_adapters({"kanban": {}})}

    assert adapters["hermes"]["enabled"] is True
    assert adapters["codex"]["enabled"] is False
    assert adapters["codex"]["availability"]["available"] is False
    assert "human" not in adapters
    assert "remote-service" not in adapters


def test_agent_adapters_read_legacy_worker_adapters_key(profile_home, tmp_path):
    command = _executable(tmp_path / "bin" / "codex")
    config = {
        "kanban": {
            "worker_adapters": {
                "codex": {
                    "enabled": True,
                    "command": command,
                    "argv_template": ["{command}", "{prompt}"],
                }
            }
        }
    }

    adapters = {a["id"]: a for a in kw.agent_adapters(config)}

    assert adapters["codex"]["enabled"] is True
    assert adapters["codex"]["available"] is True
    assert adapters["codex"]["config"]["command"] == command


def test_local_route_matrix_covers_hermes_codex_and_pi_without_claude_code(
    profile_home, tmp_path
):
    assert LOCAL_WORKER_ROUTE_CASES == ("hermes", "codex", "pi")
    assert "claude-code" not in LOCAL_WORKER_ROUTE_CASES

    adapter_commands = {
        adapter: _executable(tmp_path / "bin" / adapter)
        for adapter in LOCAL_WORKER_ROUTE_CASES
    }
    agent_adapters = {
        "hermes": {
            "enabled": True,
            "command": adapter_commands["hermes"],
        },
        "codex": {
            "enabled": True,
            "command": adapter_commands["codex"],
            "argv_template": ["{command}", "exec", "--cd", "{workspace}", "{prompt}"],
            "context_window": 200000,
            "reasoning_effort": "high",
        },
        "pi": {
            "enabled": True,
            "command": adapter_commands["pi"],
            "argv_template": ["{command}", "--print", "--thinking", "{reasoning_effort}", "{prompt}"],
            "context_window": 200000,
            "reasoning_effort": "high",
        },
    }
    for adapter in LOCAL_WORKER_ROUTE_CASES:
        profile = f"{adapter}-worker"
        profile_dir = _profile(profile_home, profile)
        profiles_mod.write_profile_agent_adapter_policy(
            profile_dir,
            agent_adapter_policy={"primary_agent_adapter": adapter},
        )
    config = {"kanban": {"agent_adapters": agent_adapters}}

    adapter_entries = {a["id"]: a for a in kw.agent_adapters(config)}
    for adapter in LOCAL_WORKER_ROUTE_CASES:
        route = kw.resolve_worker_route(f"{adapter}-worker", config)

        assert route.profile == f"{adapter}-worker"
        assert route.worker == adapter
        assert route.adapter == adapter
        assert route.route_source == "profile_config"
        assert route.spawn_mode == "auto"
        assert route.spawnable is True
        assert route.availability.available is True
        assert adapter_entries[adapter]["available"] is True


def test_validate_agent_adapter_config_normalizes_editable_fields(profile_home):
    normalized = kw.validate_agent_adapter_config(
        {
            "codex": {
                "enabled": "true",
                "command": "codex",
                "argv_template": ["{command}", "{prompt}"],
                "context_window": "200000",
                "reasoning_effort": "high",
            }
        }
    )

    assert normalized["codex"] == {
        "enabled": True,
        "command": "codex",
        "argv_template": ["{command}", "{prompt}"],
        "context_window": 200000,
        "reasoning_effort": "high",
    }

    with pytest.raises(ValueError, match="unknown agent adapter"):
        kw.validate_agent_adapter_config({"bogus": {"enabled": True}})

    with pytest.raises(ValueError, match="context_window"):
        kw.validate_agent_adapter_config({"codex": {"context_window": 0}})
