"""Tests for profile metadata plus profile config Kanban policy
and the profile_describer LLM module.
"""

from __future__ import annotations

import json as jsonlib
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from hermes_cli import profiles as profiles_mod
from hermes_cli import profile_describer as describer


@pytest.fixture
def profile_env(tmp_path, monkeypatch):
    """Set up an isolated HERMES_HOME with a default profile dir."""
    home = tmp_path / ".hermes"
    home.mkdir()
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    return home


def test_read_profile_meta_empty_when_missing(profile_env):
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta == {
        "description": "",
        "description_auto": False,
        "agent_adapter_policy": {
            "primary_agent_adapter": "hermes",
            "preferred_external_agent_adapters": [],
            "external_agent_adapter_usage": "",
        },
        "worker_policy": {
            "primary_worker": "hermes",
            "preferred_external_workers": [],
            "external_worker_usage": "",
        },
    }


def test_write_and_read_profile_meta(profile_env):
    profiles_mod.write_profile_meta(
        profile_env,
        description="a useful researcher",
        description_auto=False,
    )
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "a useful researcher"
    assert meta["description_auto"] is False


def test_write_profile_meta_preserves_other_fields(profile_env):
    # First write sets description_auto=True; second write only updates
    # description and leaves description_auto unchanged.
    profiles_mod.write_profile_meta(
        profile_env,
        description="auto-gen",
        description_auto=True,
    )
    profiles_mod.write_profile_meta(profile_env, description="edited by hand")
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "edited by hand"
    assert meta["description_auto"] is True


def test_write_and_read_profile_agent_adapter_policy(profile_env):
    profiles_mod.write_profile_meta(
        profile_env,
        description="routes backend work",
        agent_adapter_policy={
            "primary_agent_adapter": "codex",
            "preferred_external_agent_adapters": ["codex", "claude-code"],
            "external_agent_adapter_usage": "use when a visible Codex thread is needed",
        },
    )
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "routes backend work"
    assert meta["agent_adapter_policy"] == {
        "primary_agent_adapter": "codex",
        "preferred_external_agent_adapters": ["codex", "claude-code"],
        "external_agent_adapter_usage": "use when a visible Codex thread is needed",
    }
    profile_raw = (profile_env / "profile.yaml").read_text(encoding="utf-8")
    config_raw = (profile_env / "config.yaml").read_text(encoding="utf-8")
    assert "agent_adapter_policy:" not in profile_raw
    assert "worker_policy:" not in profile_raw
    assert "agent_adapter:" in config_raw
    assert "primary: codex" in config_raw


def test_write_profile_meta_description_preserves_agent_adapter_policy(profile_env):
    profiles_mod.write_profile_meta(
        profile_env,
        agent_adapter_policy={
            "primary_agent_adapter": "codex",
            "preferred_external_agent_adapters": ["codex"],
            "external_agent_adapter_usage": "visible thread work",
        },
    )
    profiles_mod.write_profile_meta(profile_env, description="edited")
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "edited"
    assert meta["agent_adapter_policy"]["primary_agent_adapter"] == "codex"
    assert meta["agent_adapter_policy"]["preferred_external_agent_adapters"] == ["codex"]
    assert meta["agent_adapter_policy"]["external_agent_adapter_usage"] == "visible thread work"


def test_write_profile_meta_agent_adapter_policy_preserves_description(profile_env):
    profiles_mod.write_profile_meta(
        profile_env,
        description="curated description",
        description_auto=False,
    )
    profiles_mod.write_profile_meta(
        profile_env,
        agent_adapter_policy={"primary_agent_adapter": "claude-code"},
    )
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "curated description"
    assert meta["description_auto"] is False
    assert meta["agent_adapter_policy"]["primary_agent_adapter"] == "claude-code"
    assert meta["agent_adapter_policy"]["preferred_external_agent_adapters"] == []


def test_read_profile_meta_accepts_legacy_worker_policy(profile_env):
    (profile_env / "profile.yaml").write_text(
        "\n".join([
            "worker_policy:",
            "  primary_worker: pi",
            "  preferred_external_workers:",
            "    - pi",
            "  external_worker_usage: visible thread work",
            "",
        ]),
        encoding="utf-8",
    )

    meta = profiles_mod.read_profile_meta(profile_env)

    assert meta["agent_adapter_policy"] == {
        "primary_agent_adapter": "pi",
        "preferred_external_agent_adapters": ["pi"],
        "external_agent_adapter_usage": "visible thread work",
    }
    assert meta["worker_policy"]["primary_worker"] == "pi"


def test_write_profile_meta_migrates_legacy_worker_policy_to_config(profile_env):
    (profile_env / "profile.yaml").write_text(
        "\n".join([
            "description: old",
            "worker_policy:",
            "  primary_worker: pi",
            "  preferred_external_workers:",
            "    - pi",
            "  external_worker_usage: visible thread work",
            "",
        ]),
        encoding="utf-8",
    )

    profiles_mod.write_profile_meta(profile_env, description="edited")

    meta = profiles_mod.read_profile_meta(profile_env)
    profile_raw = (profile_env / "profile.yaml").read_text(encoding="utf-8")
    config_raw = (profile_env / "config.yaml").read_text(encoding="utf-8")
    assert meta["description"] == "edited"
    assert meta["agent_adapter_policy"]["primary_agent_adapter"] == "pi"
    assert "worker_policy:" not in profile_raw
    assert "agent_adapter:" in config_raw
    assert "primary: pi" in config_raw


def test_write_profile_meta_removes_legacy_role_type(profile_env):
    (profile_env / "profile.yaml").write_text(
        "description: old\nrole_type: legacy-tool-lane\n",
        encoding="utf-8",
    )

    profiles_mod.write_profile_meta(profile_env, description="new")

    meta = profiles_mod.read_profile_meta(profile_env)
    assert "role_type" not in meta
    assert "role_type" not in (profile_env / "profile.yaml").read_text(encoding="utf-8")


def test_write_profile_meta_rejects_missing_dir(tmp_path):
    bogus = tmp_path / "does_not_exist"
    with pytest.raises(FileNotFoundError):
        profiles_mod.write_profile_meta(bogus, description="x")


def test_read_profile_meta_tolerates_corrupt_yaml(profile_env):
    (profile_env / "profile.yaml").write_text("not: valid: yaml: [unclosed")
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == ""
    assert meta["description_auto"] is False
    assert meta["worker_policy"]["primary_worker"] == "hermes"


# ---------------------------------------------------------------------------
# profile_describer module
# ---------------------------------------------------------------------------


def _fake_aux_response(content: str):
    resp = MagicMock()
    resp.choices = [MagicMock()]
    resp.choices[0].message.content = content
    return resp


def _patch_aux_client(content: str):
    client = MagicMock()
    client.chat.completions.create = MagicMock(return_value=_fake_aux_response(content))
    return patch(
        "agent.auxiliary_client.get_text_auxiliary_client",
        return_value=(client, "test-model"),
    )


def test_describer_writes_description_with_auto_true(profile_env, monkeypatch):
    # Pretend "myprof" is a registered profile pointing at profile_env.
    monkeypatch.setattr(
        profiles_mod, "profile_exists", lambda n: n == "myprof",
    )
    monkeypatch.setattr(
        profiles_mod, "normalize_profile_name", lambda n: n,
    )
    monkeypatch.setattr(
        profiles_mod, "get_profile_dir", lambda n: profile_env,
    )

    payload = jsonlib.dumps({"description": "writes Python codebases"})
    with _patch_aux_client(payload), patch(
        "agent.auxiliary_client.get_auxiliary_extra_body", return_value={}
    ):
        outcome = describer.describe_profile("myprof")

    assert outcome.ok, outcome.reason
    assert outcome.description == "writes Python codebases"
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "writes Python codebases"
    assert meta["description_auto"] is True


def test_describer_refuses_to_overwrite_user_authored(profile_env, monkeypatch):
    profiles_mod.write_profile_meta(
        profile_env, description="curated", description_auto=False,
    )
    monkeypatch.setattr(profiles_mod, "profile_exists", lambda n: n == "myprof")
    monkeypatch.setattr(profiles_mod, "normalize_profile_name", lambda n: n)
    monkeypatch.setattr(profiles_mod, "get_profile_dir", lambda n: profile_env)

    outcome = describer.describe_profile("myprof")
    assert outcome.ok is False
    assert "already has a user-authored description" in outcome.reason
    # Description unchanged
    assert profiles_mod.read_profile_meta(profile_env)["description"] == "curated"


def test_describer_overwrite_flag_replaces_user_authored(profile_env, monkeypatch):
    profiles_mod.write_profile_meta(
        profile_env, description="curated", description_auto=False,
    )
    monkeypatch.setattr(profiles_mod, "profile_exists", lambda n: n == "myprof")
    monkeypatch.setattr(profiles_mod, "normalize_profile_name", lambda n: n)
    monkeypatch.setattr(profiles_mod, "get_profile_dir", lambda n: profile_env)

    payload = jsonlib.dumps({"description": "new auto-gen"})
    with _patch_aux_client(payload), patch(
        "agent.auxiliary_client.get_auxiliary_extra_body", return_value={}
    ):
        outcome = describer.describe_profile("myprof", overwrite=True)
    assert outcome.ok, outcome.reason
    meta = profiles_mod.read_profile_meta(profile_env)
    assert meta["description"] == "new auto-gen"
    assert meta["description_auto"] is True


def test_describer_handles_malformed_llm_response(profile_env, monkeypatch):
    monkeypatch.setattr(profiles_mod, "profile_exists", lambda n: n == "myprof")
    monkeypatch.setattr(profiles_mod, "normalize_profile_name", lambda n: n)
    monkeypatch.setattr(profiles_mod, "get_profile_dir", lambda n: profile_env)

    # Non-JSON: describer falls back to taking the first paragraph as the description.
    with _patch_aux_client("Plain text description that sneaks in"), patch(
        "agent.auxiliary_client.get_auxiliary_extra_body", return_value={}
    ):
        outcome = describer.describe_profile("myprof")
    assert outcome.ok
    assert "Plain text description" in (outcome.description or "")


def test_describer_returns_false_when_profile_missing(profile_env, monkeypatch):
    monkeypatch.setattr(profiles_mod, "profile_exists", lambda n: False)
    monkeypatch.setattr(profiles_mod, "normalize_profile_name", lambda n: n)
    outcome = describer.describe_profile("ghost")
    assert outcome.ok is False
    assert "not found" in outcome.reason
