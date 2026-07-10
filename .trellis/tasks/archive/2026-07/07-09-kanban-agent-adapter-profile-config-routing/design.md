# Technical Design

## Data Flow

```text
Kanban task.assignee
  -> resolve as Hermes profile name
  -> read profiles/<profile>/config.yaml kanban.agent_adapter
  -> claim task and write task_runs route fields
  -> spawn hermes/codex/pi adapter
  -> agent completes or blocks task
  -> record external_run_id best-effort and clean up process
```

## Configuration Contract

Canonical profile config:

```yaml
kanban:
  agent_adapter:
    primary: pi
    preferred:
      - pi
      - codex
    notes: "frontend task 默认交给 Pi"
```

Compatibility:

- Existing `profile.yaml.agent_adapter_policy.primary_agent_adapter` is read as legacy input.
- New writes go only to `config.yaml`.
- Existing `worker_policy` and `primary_worker` aliases stay as read-only compatibility input where already supported.

## Routing Contract

- `assignee == <profile>` is the only automatic dispatch route.
- If the profile has `kanban.agent_adapter.primary`, use that adapter and set `route_source=profile_config`.
- If only legacy `profile.yaml.agent_adapter_policy` exists, use it with `route_source=profile_policy_legacy`.
- If no policy exists, default to `hermes` with `route_source=profile_default`.
- If `assignee` is not a known profile, return a non-spawnable route with a clear reason.
- `kanban.lanes` is no longer a new routing surface. Existing config may remain on disk but is ignored by the main dispatcher.

## API/UI Contract

- `GET /profiles` returns profile metadata plus `agent_adapter_policy` from `config.yaml`.
- `PATCH /profiles/{profile}` saves `agent_adapter_policy` into `config.yaml`.
- Dashboard removes Lane routing UI and no longer fetches or persists `/lanes`.
- Compatibility `/lanes` endpoints return 410 for old clients; they are not a writable configuration surface.

## External Adapter Contract

Spawn prompt must include:

- board id
- task id
- profile
- agent adapter
- workspace path if known
- task title/body
- exact `complete` and `block` command examples

Adapter process lifecycle:

- Store `worker_pid` and log path in `task_runs`.
- When a task is completed/blocked, update run outcome, then best-effort resolve session id and terminate any still-running external process with SIGTERM.
- Never fail task completion solely because session detection or process cleanup fails.

## Diagnostics Contract

`hermes kanban diagnostics --runtime-hash` prints:

- repo `hermes_cli/kanban_db.py` hash when discoverable
- installed/imported `hermes_cli/kanban_db.py` hash
- gateway pids and command lines
- current module import path
- latest gateway log mtime when available

This command is diagnostic-only and must not mutate config or board state.

## Rollout And Rollback

- Rollout is backward-compatible because legacy profile policy is still read.
- Existing lane config is ignored for new route decisions; if a user still depends on it, the rollback path is to restore the previous dispatcher code or migrate that assignee to a real profile.
- Runtime deployment requires copying changed files to `/Users/blank/.hermes/hermes-agent`, restarting gateway, then verifying the diagnostic command and a real route resolution.
