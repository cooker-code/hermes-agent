"""Kanban profile routing and agent adapter registry.

This module owns the route contract between Kanban assignees, Hermes profiles,
and concrete agent adapters. It deliberately does not own task state
transitions; ``kanban_db`` remains the lifecycle owner.
"""

from __future__ import annotations

import os
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Optional

VALID_SPAWN_MODES = {"auto", "manual"}
AGENT_ADAPTER_CONFIG_KEYS = {
    "enabled",
    "command",
    "argv_template",
    "context_window",
    "reasoning_effort",
}
# Backward-compatible alias for older imports while the public name moves to
# agent adapter.
WORKER_ADAPTER_CONFIG_KEYS = AGENT_ADAPTER_CONFIG_KEYS
ROUTE_SOURCE_PROFILE_CONFIG = "profile_config"
ROUTE_SOURCE_PROFILE_POLICY_LEGACY = "profile_policy_legacy"
ROUTE_SOURCE_PROFILE_DEFAULT = "profile_default"
ROUTE_SOURCE_PROFILE_POLICY = ROUTE_SOURCE_PROFILE_CONFIG
ROUTE_SOURCE_LEGACY_HERMES_PROFILE = ROUTE_SOURCE_PROFILE_DEFAULT
ROUTE_SOURCE_UNRESOLVED = "unresolved"


@dataclass(frozen=True)
class AgentAdapterSpec:
    id: str
    display_name: str
    kind: str
    description: str
    enabled_by_default: bool
    spawn_modes: tuple[str, ...]
    command: Optional[str] = None
    capabilities: tuple[str, ...] = field(default_factory=tuple)
    supports_external_run_id: bool = False
    default_timeout_seconds: Optional[int] = None
    default_heartbeat_seconds: Optional[int] = None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["spawn_modes"] = list(self.spawn_modes)
        data["capabilities"] = list(self.capabilities)
        return data


@dataclass(frozen=True)
class WorkerAvailability:
    available: bool
    reason: str = ""
    command: Optional[str] = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "available": self.available,
            "reason": self.reason,
            "command": self.command,
        }


@dataclass(frozen=True, init=False)
class WorkerRoute:
    assignee: str
    profile: Optional[str]
    worker: Optional[str]
    adapter: Optional[str]
    route_source: str
    spawn_mode: str = "manual"
    spawnable: bool = False
    reason: str = ""
    availability: WorkerAvailability = field(
        default_factory=lambda: WorkerAvailability(False, "unresolved route")
    )

    def __init__(
        self,
        *,
        assignee: Optional[str] = None,
        lane: Optional[str] = None,
        profile: Optional[str],
        worker: Optional[str],
        adapter: Optional[str],
        route_source: str,
        spawn_mode: str = "manual",
        spawnable: bool = False,
        reason: str = "",
        availability: Optional[WorkerAvailability] = None,
    ) -> None:
        object.__setattr__(self, "assignee", str(assignee if assignee is not None else lane or ""))
        object.__setattr__(self, "profile", profile)
        object.__setattr__(self, "worker", worker)
        object.__setattr__(self, "adapter", adapter)
        object.__setattr__(self, "route_source", route_source)
        object.__setattr__(self, "spawn_mode", spawn_mode)
        object.__setattr__(self, "spawnable", spawnable)
        object.__setattr__(self, "reason", reason)
        object.__setattr__(
            self,
            "availability",
            availability or WorkerAvailability(False, "unresolved route"),
        )

    @property
    def lane(self) -> str:
        """Backward-compatible alias for older callers."""
        return self.assignee

    def to_dict(self) -> dict[str, Any]:
        return {
            "assignee": self.assignee,
            "lane": self.assignee,
            "profile": self.profile,
            "agent_adapter": self.adapter,
            "worker": self.worker,
            "adapter": self.adapter,
            "route_source": self.route_source,
            "spawn_mode": self.spawn_mode,
            "spawnable": self.spawnable,
            "reason": self.reason,
            "availability": self.availability.to_dict(),
        }


BUILTIN_AGENT_ADAPTERS: dict[str, AgentAdapterSpec] = {
    "hermes": AgentAdapterSpec(
        id="hermes",
        display_name="Hermes Profile",
        kind="local_process",
        description="Launch a Hermes CLI worker with the resolved business profile.",
        enabled_by_default=True,
        spawn_modes=("auto", "manual"),
        command="hermes",
        capabilities=(
            "auto_spawn",
            "worker_pid",
            "heartbeat",
            "workspace",
            "log_file",
            "interrupt",
        ),
        default_heartbeat_seconds=30,
    ),
    "codex": AgentAdapterSpec(
        id="codex",
        display_name="Codex CLI",
        kind="local_process",
        description="Launch a local Codex worker process for a Kanban task.",
        enabled_by_default=False,
        spawn_modes=("auto", "manual"),
        command="codex",
        capabilities=("auto_spawn", "worker_pid", "workspace", "log_file"),
    ),
    "claude-code": AgentAdapterSpec(
        id="claude-code",
        display_name="Claude Code",
        kind="local_process",
        description="Launch a local Claude Code worker process for a Kanban task.",
        enabled_by_default=False,
        spawn_modes=("auto", "manual"),
        command="claude",
        capabilities=("auto_spawn", "worker_pid", "workspace", "log_file"),
    ),
    "pi": AgentAdapterSpec(
        id="pi",
        display_name="Pi",
        kind="local_process",
        description="Launch a local Pi worker process for a Kanban task.",
        enabled_by_default=False,
        spawn_modes=("auto", "manual"),
        command="pi",
        capabilities=("auto_spawn", "worker_pid", "workspace", "log_file"),
    ),
}


BUILTIN_ADAPTERS = BUILTIN_AGENT_ADAPTERS


def adapter_catalog() -> dict[str, AgentAdapterSpec]:
    """Return registered agent adapters keyed by id."""
    return dict(BUILTIN_AGENT_ADAPTERS)


def _kanban_cfg(config: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    if config is None:
        try:
            from hermes_cli.config import load_config_readonly

            config = load_config_readonly()
        except Exception:
            config = {}
    raw = config.get("kanban") if isinstance(config, dict) else {}
    return raw if isinstance(raw, dict) else {}


def _adapter_configs(config: Optional[dict[str, Any]] = None) -> dict[str, dict[str, Any]]:
    kanban_cfg = _kanban_cfg(config)
    # `agent_adapters` is the canonical key. `worker_adapters` is a
    # compatibility fallback for existing user config created before the rename.
    raw_legacy = kanban_cfg.get("worker_adapters")
    raw = kanban_cfg.get("agent_adapters")
    merged_raw: dict[str, Any] = {}
    if isinstance(raw_legacy, dict):
        merged_raw.update(raw_legacy)
    if isinstance(raw, dict):
        merged_raw.update(raw)
    if not merged_raw:
        return {}
    out: dict[str, dict[str, Any]] = {}
    for key, value in merged_raw.items():
        adapter_id = str(key).strip()
        if adapter_id and isinstance(value, dict):
            out[adapter_id] = dict(value)
    return out


def _bool_config(value: Any, default: bool) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
    return bool(value)


def _normalize_spawn_mode(value: Any, default: str = "auto") -> str:
    mode = str(value or default).strip().lower()
    return mode if mode in VALID_SPAWN_MODES else default


def _adapter_config(adapter_id: str, config: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    return _adapter_configs(config).get(adapter_id, {})


def adapter_config(adapter_id: str, config: Optional[dict[str, Any]] = None) -> dict[str, Any]:
    """Return user config for one adapter."""
    return dict(_adapter_config(adapter_id, config))


def normalize_agent_adapter_config(adapter_id: str, value: dict[str, Any]) -> dict[str, Any]:
    """Normalize user-editable agent adapter config fields."""
    if adapter_id not in BUILTIN_AGENT_ADAPTERS:
        raise ValueError(f"unknown agent adapter {adapter_id}")
    if not isinstance(value, dict):
        raise ValueError(f"agent adapter {adapter_id} must be an object")
    normalized: dict[str, Any] = {}

    if "enabled" in value:
        normalized["enabled"] = _bool_config(value.get("enabled"), False)

    if "command" in value:
        command = str(value.get("command") or "").strip()
        if command:
            normalized["command"] = command

    if "argv_template" in value:
        raw_template = value.get("argv_template")
        if raw_template in (None, ""):
            pass
        elif not isinstance(raw_template, list):
            raise ValueError(f"agent adapter {adapter_id} argv_template must be a list")
        else:
            template = [str(part) for part in raw_template if str(part)]
            if template:
                normalized["argv_template"] = template

    if "context_window" in value:
        raw_context = value.get("context_window")
        if raw_context in (None, ""):
            pass
        else:
            try:
                context_window = int(raw_context)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"agent adapter {adapter_id} context_window must be a positive integer"
                ) from exc
            if context_window <= 0:
                raise ValueError(
                    f"agent adapter {adapter_id} context_window must be a positive integer"
                )
            normalized["context_window"] = context_window

    if "reasoning_effort" in value:
        reasoning_effort = str(value.get("reasoning_effort") or "").strip()
        if reasoning_effort:
            normalized["reasoning_effort"] = reasoning_effort

    return normalized


def normalize_worker_adapter_config(adapter_id: str, value: dict[str, Any]) -> dict[str, Any]:
    return normalize_agent_adapter_config(adapter_id, value)


def validate_agent_adapter_config(
    adapters: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Validate and normalize a full ``kanban.agent_adapters`` payload."""
    if not isinstance(adapters, dict):
        raise ValueError("agent_adapters must be an object")
    normalized: dict[str, dict[str, Any]] = {}
    for raw_key, raw_value in adapters.items():
        adapter_id = str(raw_key).strip()
        if not adapter_id:
            raise ValueError("agent adapter id is required")
        normalized[adapter_id] = normalize_agent_adapter_config(adapter_id, raw_value)
    return normalized


def validate_worker_adapter_config(
    adapters: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    return validate_agent_adapter_config(adapters)


def _command_available(command: str) -> tuple[bool, Optional[str]]:
    if not command:
        return False, None
    if os.path.isabs(command) or os.path.dirname(command):
        expanded = os.path.expanduser(command)
        return (os.path.isfile(expanded) and os.access(expanded, os.X_OK), expanded)
    resolved = shutil.which(command)
    return (bool(resolved), resolved)


def adapter_availability(
    adapter_id: str,
    config: Optional[dict[str, Any]] = None,
) -> WorkerAvailability:
    spec = BUILTIN_AGENT_ADAPTERS.get(adapter_id)
    if spec is None:
        return WorkerAvailability(False, f"unknown agent adapter {adapter_id}")
    cfg = _adapter_config(adapter_id, config)
    enabled = _bool_config(cfg.get("enabled"), spec.enabled_by_default)
    if not enabled:
        return WorkerAvailability(False, f"agent adapter {adapter_id} is disabled")
    if spec.kind != "local_process":
        return WorkerAvailability(False, f"agent adapter {adapter_id} has unsupported kind {spec.kind}")
    command = str(cfg.get("command") or spec.command or "").strip()
    ok, resolved = _command_available(command)
    if not ok:
        return WorkerAvailability(False, f"command {command!r} not found", command)
    if spec.kind == "local_process" and adapter_id != "hermes" and not cfg.get("argv_template"):
        return WorkerAvailability(
            False,
            f"agent adapter {adapter_id} requires argv_template",
            resolved or command,
        )
    return WorkerAvailability(True, "", resolved or command)


def agent_adapters(config: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    """Return catalog entries with config and current availability."""
    cfgs = _adapter_configs(config)
    out: list[dict[str, Any]] = []
    for adapter_id, spec in sorted(BUILTIN_AGENT_ADAPTERS.items()):
        cfg = dict(cfgs.get(adapter_id, {}))
        availability = adapter_availability(adapter_id, config)
        entry = spec.to_dict()
        entry["config"] = cfg
        entry["enabled"] = _bool_config(cfg.get("enabled"), spec.enabled_by_default)
        entry["availability"] = availability.to_dict()
        entry["available"] = availability.available
        entry["unavailable_reason"] = availability.reason
        entry["supports_auto_spawn"] = "auto" in spec.spawn_modes and spec.kind == "local_process"
        entry["supports_external_run_id"] = spec.supports_external_run_id
        out.append(entry)
    return out


def worker_adapters(config: Optional[dict[str, Any]] = None) -> list[dict[str, Any]]:
    return agent_adapters(config)


def _profiles_by_name() -> dict[str, Any]:
    try:
        from hermes_cli import profiles as profiles_mod

        return {p.name: p for p in profiles_mod.list_profiles()}
    except Exception:
        return {}


def _profile_exists(name: Optional[str], profiles: dict[str, Any]) -> bool:
    if not name:
        return False
    if name in profiles:
        return True
    try:
        from hermes_cli import profiles as profiles_mod

        return bool(profiles_mod.profile_exists(name))
    except Exception:
        return False


def _profile_agent_adapter_policy_source(profile: Any) -> str:
    path = getattr(profile, "path", None)
    if not path:
        return ROUTE_SOURCE_PROFILE_DEFAULT
    try:
        from hermes_cli import profiles as profiles_mod

        _policy, source = profiles_mod.read_profile_agent_adapter_policy_source(Path(path))
        if source in {ROUTE_SOURCE_PROFILE_CONFIG, ROUTE_SOURCE_PROFILE_POLICY_LEGACY}:
            return source
    except Exception:
        pass
    return ROUTE_SOURCE_PROFILE_DEFAULT


def _profile_primary_agent_adapter(profile: Any) -> str:
    path = getattr(profile, "path", None)
    if path:
        try:
            from hermes_cli import profiles as profiles_mod

            policy = profiles_mod.read_profile_agent_adapter_policy(Path(path))
        except Exception:
            policy = getattr(profile, "agent_adapter_policy", None)
    else:
        policy = getattr(profile, "agent_adapter_policy", None)
    if isinstance(policy, dict):
        worker = str(
            policy.get("primary_agent_adapter")
            or policy.get("primary_worker")
            or policy.get("primary")
            or ""
        ).strip()
        if worker:
            return worker
    legacy_policy = getattr(profile, "worker_policy", None)
    if isinstance(legacy_policy, dict):
        return str(
            legacy_policy.get("primary_agent_adapter")
            or legacy_policy.get("primary_worker")
            or ""
        ).strip()
    return ""


def _route_for_parts(
    *,
    assignee: str,
    profile: Optional[str],
    worker: Optional[str],
    route_source: str,
    spawn_mode: str,
    config: Optional[dict[str, Any]],
    profiles: dict[str, Any],
    lane_enabled: bool = True,
) -> WorkerRoute:
    adapter = worker
    if not lane_enabled:
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=worker,
            adapter=adapter,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=f"assignee {assignee} is disabled",
            availability=WorkerAvailability(False, f"assignee {assignee} is disabled"),
        )
    if not profile:
        return WorkerRoute(
            assignee=assignee,
            profile=None,
            worker=worker,
            adapter=adapter,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=f"assignee {assignee} has no profile",
            availability=WorkerAvailability(False, "missing profile"),
        )
    if not _profile_exists(profile, profiles):
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=worker,
            adapter=adapter,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=f"profile {profile} does not exist",
            availability=WorkerAvailability(False, f"profile {profile} does not exist"),
        )
    if not worker:
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=None,
            adapter=None,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=f"assignee {assignee} has no agent adapter",
            availability=WorkerAvailability(False, "missing agent adapter"),
        )
    spec = BUILTIN_AGENT_ADAPTERS.get(worker)
    if spec is None:
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=worker,
            adapter=worker,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=f"unknown agent adapter {worker}",
            availability=WorkerAvailability(False, f"unknown agent adapter {worker}"),
        )
    if spawn_mode not in spec.spawn_modes:
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=worker,
            adapter=worker,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=f"agent adapter {worker} does not support {spawn_mode} spawn mode",
            availability=WorkerAvailability(False, f"unsupported spawn mode {spawn_mode}"),
        )
    availability = adapter_availability(worker, config)
    if spawn_mode == "manual":
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=worker,
            adapter=worker,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason="manual route is not auto-spawned",
            availability=availability,
        )
    if not availability.available:
        return WorkerRoute(
            assignee=assignee,
            profile=profile,
            worker=worker,
            adapter=worker,
            route_source=route_source,
            spawn_mode=spawn_mode,
            spawnable=False,
            reason=availability.reason,
            availability=availability,
        )
    return WorkerRoute(
        assignee=assignee,
        profile=profile,
        worker=worker,
        adapter=worker,
        route_source=route_source,
        spawn_mode=spawn_mode,
        spawnable=True,
        reason="",
        availability=availability,
    )


def resolve_worker_route(
    assignee: Optional[str],
    config: Optional[dict[str, Any]] = None,
) -> WorkerRoute:
    """Resolve a Kanban assignee to a Hermes profile and agent adapter."""
    assignee_key = str(assignee or "").strip()
    if not assignee_key:
        return WorkerRoute(
            assignee="",
            profile=None,
            worker=None,
            adapter=None,
            route_source=ROUTE_SOURCE_UNRESOLVED,
            spawn_mode="manual",
            spawnable=False,
            reason="task has no assignee profile",
            availability=WorkerAvailability(False, "task has no assignee profile"),
        )
    profiles = _profiles_by_name()
    profile = profiles.get(assignee_key)
    if profile is not None or _profile_exists(assignee_key, profiles):
        if profile is None:
            profile = profiles.get(assignee_key)
        worker = _profile_primary_agent_adapter(profile)
        source = _profile_agent_adapter_policy_source(profile)
        if not worker:
            worker = "hermes"
            source = ROUTE_SOURCE_PROFILE_DEFAULT
        return _route_for_parts(
            assignee=assignee_key,
            profile=assignee_key,
            worker=worker,
            route_source=source,
            spawn_mode="auto",
            config=config,
            profiles=profiles,
        )
    return WorkerRoute(
        assignee=assignee_key,
        profile=None,
        worker=None,
        adapter=None,
        route_source=ROUTE_SOURCE_UNRESOLVED,
        spawn_mode="manual",
        spawnable=False,
        reason=f"unknown profile {assignee_key}",
        availability=WorkerAvailability(False, f"unknown profile {assignee_key}"),
    )
