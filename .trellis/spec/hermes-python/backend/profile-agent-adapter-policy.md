# Profile Agent Adapter Policy

## Scenario: Kanban Profile Agent Adapter Policy

### 1. Scope / Trigger

- Trigger: a change reads, writes, displays, migrates, or dispatches profile-level Kanban agent adapter policy.
- Canonical storage is the profile runtime config file:

```yaml
# ~/.hermes/profiles/<profile>/config.yaml
kanban:
  agent_adapter:
    primary: pi
    preferred:
      - pi
      - codex
    notes: "frontend task 默认交给 Pi"
```

- `profile.yaml` is metadata only: `description`, `description_auto`, and other profile description fields.
- Legacy `profile.yaml.agent_adapter_policy` / `profile.yaml.worker_policy` may be read as compatibility input, but new writes must go to `config.yaml`.

### 2. Signatures

- `hermes_cli.profiles.read_profile_agent_adapter_policy(profile_dir: Path) -> dict`
- `hermes_cli.profiles.read_profile_agent_adapter_policy_source(profile_dir: Path) -> tuple[dict, str]`
- `hermes_cli.profiles.write_profile_agent_adapter_policy(profile_dir: Path, *, agent_adapter_policy=None, worker_policy=None) -> None`
- `hermes_cli.profiles.write_profile_meta(..., agent_adapter_policy=None, worker_policy=None) -> None`
- `ProfileInfo.agent_adapter_policy: dict`
- `hermes_cli.kanban_workers.resolve_worker_route(assignee, config=None) -> WorkerRoute`
- `GET /api/plugins/kanban/profiles`
- `PATCH /api/plugins/kanban/profiles/{profile_name}`

### 3. Contracts

Normalized API/profile payload:

```python
{
    "primary_agent_adapter": str,  # default: hermes
    "preferred_external_agent_adapters": list[str],
    "external_agent_adapter_usage": str,
}
```

Canonical config keys map to normalized API keys:

| `config.yaml` | Normalized field |
| --- | --- |
| `kanban.agent_adapter.primary` | `primary_agent_adapter` |
| `kanban.agent_adapter.preferred` | `preferred_external_agent_adapters` |
| `kanban.agent_adapter.notes` | `external_agent_adapter_usage` |

`GET /profiles` includes `agent_adapter_policy` for every installed profile.

`PATCH /profiles/{profile_name}` may submit any subset of:

```json
{
  "description": "updated role description",
  "agent_adapter_policy": {
    "primary_agent_adapter": "codex",
    "preferred_external_agent_adapters": ["codex"],
    "external_agent_adapter_usage": "visible thread tasks"
  }
}
```

The description part updates `profile.yaml`; the policy part updates `config.yaml`.

PATCH semantics are sparse for both canonical and compatibility payloads:

| Submitted key | Canonical update |
| --- | --- |
| `primary_agent_adapter` / `primary_worker` / `primary` | `primary_agent_adapter` only |
| `preferred_external_agent_adapters` / `preferred_external_workers` / `preferred` | `preferred_external_agent_adapters` only |
| `external_agent_adapter_usage` / `external_worker_usage` / `notes` | `external_agent_adapter_usage` only |

Omitted fields preserve their current values. Translate legacy keys to a sparse canonical patch before merging; never merge raw legacy keys beside canonical keys.

### 4. Routing Contract

- Dispatcher resolves `task.assignee` only as a profile name.
- If `kanban.agent_adapter.primary` exists in the profile config, route source is `profile_config`.
- If only legacy `profile.yaml.agent_adapter_policy` or `worker_policy` exists, route source is `profile_policy_legacy`.
- If no policy exists, route source is `profile_default` and adapter is `hermes`.
- If assignee is not a known profile, route source is `unresolved` and dispatcher must not auto-spawn.
- `kanban.lanes` is not a supported dispatch source.

### 5. Validation & Error Matrix

- Missing `config.yaml` policy -> fallback to legacy profile policy or default `hermes`.
- Corrupt `config.yaml` -> fallback to legacy profile policy or default `hermes`; profile listing must not crash.
- Missing `profile.yaml` -> empty description metadata.
- Corrupt `profile.yaml` -> empty description metadata; profile listing must not crash.
- Partial stored policy read -> fill missing standard fields with defaults.
- Partial PATCH policy -> update only explicitly submitted fields and preserve omitted values.
- Legacy `worker_policy.primary_worker` PATCH -> update canonical `primary_agent_adapter`; it must not lose to an existing canonical key during normalization.
- `PATCH` description-only -> update description and set `description_auto=false`; preserve policy.
- `PATCH` policy-only -> update policy fields; preserve description and `description_auto`.
- Unknown agent adapter string -> preserve/display, but dispatch marks it nonspawnable via adapter catalog validation.
- Unknown profile name in PATCH -> 404.
- `/api/plugins/kanban/lanes` -> 410; do not resurrect lane routing in new UI/API.

### 6. Tests Required

- `tests/hermes_cli/test_profile_describer.py`: default metadata, corrupt YAML, legacy role_type cleanup, full policy round-trip, description-only and policy-only preservation.
- `tests/hermes_cli/test_profiles.py`: `ProfileInfo` includes policy from `config.yaml`; `list_profiles()` survives corrupt profile metadata.
- `tests/hermes_cli/test_kanban_worker_routes.py`: profile config source, legacy profile policy fallback, unknown profile unresolved, no lane override.
- `tests/plugins/test_kanban_dashboard_plugin.py`: `/profiles` payload, canonical and legacy sparse PATCH preservation, `/board.profile_policies`, `/lanes` 410, dashboard bundle strings.
- `tests/hermes_cli/test_kanban_decompose.py`: roster prompt includes policy hints without changing LLM output schema.

### 7. Wrong vs Correct

#### Wrong

```python
merged = {**current_policy, **legacy_worker_policy}
return normalize(merged)
```

If `current_policy` already has `primary_agent_adapter`, a new legacy
`primary_worker` value is silently ignored; fully normalizing the legacy
payload first would instead erase omitted preferred/usage values.

#### Correct

```python
patch = translate_explicit_fields_to_canonical(legacy_worker_policy)
merged = {**current_policy, **patch}
write_canonical_policy(merged)
```

Sparse canonical translation gives submitted legacy values the correct
precedence while preserving fields the caller did not send.
