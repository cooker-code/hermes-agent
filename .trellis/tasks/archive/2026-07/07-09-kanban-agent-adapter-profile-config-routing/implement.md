# Implementation Plan

1. Update Trellis/spec documentation to state the new profile `config.yaml` contract and the removal of Lane routing from the supported Kanban routing model.
2. Change profile policy helpers so canonical reads/writes use `profiles/<profile>/config.yaml` under `kanban.agent_adapter`, with legacy `profile.yaml` fallback.
3. Simplify Kanban route resolution to profile-only dispatch and remove Lane routing from the dashboard's normal API/UI flow.
4. Enhance external adapter spawning:
   - build rich task prompt from board/task/profile/adapter data
   - record external session id best-effort
   - clean up still-running adapter processes after done/blocked
5. Add runtime hash diagnostics under the existing `hermes kanban` CLI surface.
6. Update focused tests:
   - profile config read/write
   - profile-only route resolution
   - dashboard absence of Lane routing calls/text
   - prompt/session/process cleanup helpers
   - runtime hash diagnostic output
7. Run targeted test suites, deploy changed files to installed runtime, restart gateway, and run local runtime verification commands.

## Validation Commands

```bash
scripts/run_tests.sh tests/hermes_cli/test_kanban_worker_routes.py -q
scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q -k "adapter or diagnostics or cleanup or external_run_id"
scripts/run_tests.sh tests/hermes_cli/test_profiles.py tests/hermes_cli/test_profile_describer.py tests/plugins/test_kanban_dashboard_plugin.py -q
node --check plugins/kanban/dashboard/dist/index.js
```

Runtime validation:

```bash
hermes kanban diagnostics --runtime-hash
launchctl kickstart -k gui/$(id -u)/com.blank.hermes.gateway
hermes kanban diagnostics --runtime-hash
```
