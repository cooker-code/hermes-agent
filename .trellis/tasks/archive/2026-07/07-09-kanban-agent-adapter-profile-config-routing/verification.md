# Verification

## Local Tests

All commands ran from `/Users/blank/wangliang/gitcode/hermes-agent`.

```bash
scripts/run_tests.sh tests/hermes_cli/test_kanban_worker_routes.py -q
# 9 passed

scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q -k "adapter or diagnostics or cleanup or external_run_id or external_session or dispatch"
# 46 passed

scripts/run_tests.sh tests/hermes_cli/test_profiles.py tests/hermes_cli/test_profile_describer.py tests/plugins/test_kanban_dashboard_plugin.py tests/hermes_cli/test_kanban_cli.py -q -k "agent_adapter or profile_meta or metadata or lanes_endpoint or workspace_default or resolved_route or route_preview or bundle_contains or runtime_hash"
# 30 passed

scripts/run_tests.sh tests/hermes_cli/test_kanban_decompose.py -q -k "agent_adapter"
# 1 passed

node --check plugins/kanban/dashboard/dist/index.js
python3 -m py_compile hermes_cli/profiles.py hermes_cli/kanban_workers.py hermes_cli/kanban_db.py hermes_cli/kanban.py plugins/kanban/dashboard/plugin_api.py
```

## Residual Scan

```bash
rg -n "LaneRoutingSection|\$\{API\}/lanes|configured_lanes|Add explicit lane|Save lane|Profile fallback rows|Flow: Lane routing|Lanes by profile|\{lane\}|Assigned to lane|worker adapters|Worker adapters" plugins/kanban/dashboard/dist/index.js plugins/kanban/dashboard/dist/style.css hermes_cli/kanban_workers.py tests/plugins/test_kanban_dashboard_plugin.py
```

Only negative test assertions remain.

## Runtime Deployment

Copied the runtime files into `/Users/blank/.hermes/hermes-agent` and backed up replaced files at:

```text
/Users/blank/.hermes/hermes-agent/.deploy-backups/kanban-agent-adapter-profile-config-20260709-222721
```

Deployed runtime files:

- `/Users/blank/.hermes/hermes-agent/hermes_cli/profiles.py`
- `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_workers.py`
- `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_db.py`
- `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban.py`
- `/Users/blank/.hermes/hermes-agent/plugins/kanban/dashboard/plugin_api.py`
- `/Users/blank/.hermes/hermes-agent/plugins/kanban/dashboard/dist/index.js`
- `/Users/blank/.hermes/hermes-agent/plugins/kanban/dashboard/dist/style.css`

## Profile Migration

Executed installed profile helper from `/Users/blank/.hermes/hermes-agent` to migrate legacy `profile.yaml` policy into each profile `config.yaml -> kanban.agent_adapter`.

Result:

| Profile | Source After Migration | Primary Agent Adapter | `profile.yaml` Still Has Policy |
|---|---|---:|---|
| backend | `profile_config` | `codex` | false |
| code-engineer | `profile_config` | `hermes` | false |
| content-writer | `profile_config` | `codex` | false |
| data-engineer | `profile_config` | `hermes` | false |
| finance | `profile_config` | `codex` | false |
| frontend | `profile_config` | `pi` | false |
| reviewer | `profile_config` | `codex` | false |

## Gateway Restart

Before restart:

```text
51872 /Users/blank/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
```

Restart command:

```bash
launchctl kickstart -k gui/$(id -u)/ai.hermes.gateway
```

After restart:

```text
91026 /Users/blank/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
```

## Runtime Hash

Command:

```bash
cd /Users/blank/.hermes/hermes-agent
venv/bin/python -m hermes_cli.main kanban diagnostics --runtime-hash --json
```

Result:

- imported path: `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_db.py`
- cwd path: `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_db.py`
- installed path: `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_db.py`
- all three SHA-256 values matched: `142bdbec3ce0aad714676e778c7a68e89e4f3fd44536b91e4b4cf8609cfa2087`
- gateway pid after restart: `91026`

## Real Board Dry Run

Created real board:

```text
agent-adapter-profile-config-verify
```

Created four real ready tasks and ran dispatcher dry-run:

```bash
venv/bin/python -m hermes_cli.main kanban --board agent-adapter-profile-config-verify dispatch --dry-run --max 10 --json
```

Dry-run selected all four tasks without spawning real agents.

Resolved routes from the real board tasks:

| Task | Assignee | Profile | Agent Adapter | Route Source | Spawnable |
|---|---|---|---|---|---|
| `t_553869af` | `frontend` | `frontend` | `pi` | `profile_config` | true |
| `t_ed8da91d` | `backend` | `backend` | `codex` | `profile_config` | true |
| `t_22c4f10a` | `code-engineer` | `code-engineer` | `hermes` | `profile_config` | true |
| `t_6dd6a32f` | `reviewer` | `reviewer` | `codex` | `profile_config` | true |

Cleanup:

- Marked all four verification tasks done.
- Archived all four tasks.
- Board stats after cleanup: `by_status={}`, `by_assignee={}`, `oldest_ready_age_seconds=null`.

## Removed `/lanes` Runtime Check

Using deployed code through FastAPI `TestClient`:

| Request | Status | Result |
|---|---:|---|
| `GET /api/plugins/kanban/lanes` | 410 | Lane routing removed |
| `PUT /api/plugins/kanban/lanes` | 410 | Lane routing removed |
