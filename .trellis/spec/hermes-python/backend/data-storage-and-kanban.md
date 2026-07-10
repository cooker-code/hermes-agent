# 数据存储与 Kanban

## SQLite 使用原则

Hermes 本地状态以 SQLite 为主。新增状态前先确认是否已有数据库拥有该领域。

| 领域 | 文件 | 说明 |
|---|---|---|
| 会话 | `hermes_state.py::SessionDB` | session、message、FTS/search |
| Kanban | `hermes_cli/kanban_db.py` | board、task、task_runs、events、comments |
| Projects | `hermes_cli/projects_db.py` | dashboard/desktop project metadata |
| Auth/Audit | `hermes_cli/dashboard_auth/*` | dashboard session、OAuth、audit |

不要用临时 JSON 文件替代已有 SQLite owner，除非该状态天然是短生命周期 cache。

## Schema 兼容

- 迁移要兼容旧数据库；新增列优先 nullable 或有默认值。
- 读路径要兼容旧行缺字段。
- 添加字段后，API/dashboard 展示不能假定所有历史数据都有新字段。
- 测试要覆盖旧 DB 或旧 row shape。

参考：`hermes_cli/sqlite_util.py`、`tests/hermes_cli/test_kanban_db.py`。

## Kanban board 设计

Kanban 是跨 profile、跨 worker 的协调原语：

- 默认 board 在 shared Hermes root 的 `kanban.db`。
- 多 board 在 `<root>/kanban/boards/<slug>/` 下隔离。
- board resolution 顺序：显式参数、`HERMES_KANBAN_BOARD`、`HERMES_KANBAN_DB`、`kanban/current`、`default`。
- dispatcher 会把 DB、workspace root、board 注入 worker env，保证 worker 回写同一个 board。

参考：`hermes_cli/kanban_db.py` 文件头注释。

## 并发控制

Kanban 使用 WAL + `BEGIN IMMEDIATE` + CAS 更新。

- claim task 不需要分布式锁；SQLite writer serialization 保证同一 task 只有一个 claimer 成功。
- 失败 claimer 看到 affected rows 为 0 后离开，不要添加忙等 retry loop。
- stale claim、heartbeat、crash detection 是生命周期的一部分，不能只改状态字段。

参考：`hermes_cli/kanban_db.py`、`tests/hermes_cli/test_kanban_reclaim_claim_lock_guard.py`。

## Block reason

`blocked` 不是单一语义。使用 `VALID_BLOCK_KINDS`：

- `dependency`：等待父任务或依赖完成，应该回到可自动 promote 的流。
- `needs_input`：需要用户输入。
- `capability`：缺权限、缺凭据、AI 无法完成。
- `transient`：可重试的临时问题。

不要把所有失败都写成普通 blocked；否则 cron/unblock/worker 会形成反复循环。

## Worker run 记录

每个 dispatcher-spawned worker 应有 run record：

- `task_id`
- `worker_pid` / external id
- profile / worker / adapter 信息（后续 agent adapter registry）
- started/ended/outcome
- heartbeat 和错误事件

Dashboard、diagnostics 和 CLI dry-run 应从同一生命周期数据解释状态，不各自猜测。

## Scenario: Kanban agent adapter 部署验证

### 1. Scope / Trigger

- Trigger: 修改 `kanban_workers`、`dispatch_once()`、`_spawn_agent_adapter()`、`_default_spawn()`，或改变 `kanban.agent_adapters` / profile `kanban.agent_adapter` 运行契约。
- 这类改动不能只看 pytest；如果本机有 launchd/systemd gateway，必须验证实际安装目录和重启后的 gateway 进程。
- `claude-code`、`codex`、`pi` 等真实模型 CLI 可能消耗额度；部署 smoke 应优先使用临时 fake worker 验证 spawn/env/run-record 契约，另行用 `--version` 验证真实二进制可启动。

### 2. Signatures

- `hermes_cli.kanban_workers.agent_adapters(config) -> list[dict]`
- `hermes_cli.kanban_workers.resolve_worker_route(assignee, config) -> WorkerRoute`
- `hermes_cli.kanban_db.dispatch_once(conn, ..., board=None) -> DispatchResult`
- `launchctl kickstart -k gui/<uid>/ai.hermes.gateway`
- CLI smoke commands:
  - `hermes kanban boards create <slug> --name <name>`
  - `hermes kanban --board <slug> create ...`
  - `hermes kanban --board <slug> complete ...`

### 3. Contracts

Deployment must confirm:

```text
runtime import path == /Users/blank/.hermes/hermes-agent/...
gateway status PID changed after restart
kanban dispatcher log says embedded in gateway
task_runs.worker / task_runs.adapter match hermes|codex|pi
```

Temporary smoke env:

```text
HERMES_BIN=<fake-worker>                  # only during smoke, for hermes worker
HERMES_WORKER_SMOKE_LOG=<log-path>        # only during smoke
kanban.agent_adapters.codex.command=<fake-worker>
kanban.agent_adapters.pi.command=<fake-worker>
profiles/smoke-{hermes,codex,pi}/config.yaml -> kanban.agent_adapter.primary=...
```

Restore requirements:

```text
~/.hermes/config.yaml restored byte-for-byte from backup
launchctl unsetenv HERMES_BIN
launchctl unsetenv HERMES_WORKER_SMOKE_LOG
smoke board deleted or archived
gateway restarted again on restored config
```

### 4. Validation & Error Matrix

- Import path resolves to the development checkout -> validation is not proving deployed runtime; rerun from the install root with `PYTHONPATH`/`PYTHONHOME` unset.
- Smoke leaves `HERMES_BIN` set -> future Hermes workers may run the fake script; unset and restart gateway.
- Smoke leaves temporary `smoke-*` lanes -> future tasks may route unexpectedly; restore config from backup.
- Smoke leaves ready tasks on a live board -> gateway may spawn real workers; use a dedicated board and clean it up.
- Real `codex` / `pi` command missing -> adapter availability must report unavailable before dispatch.

### 5. Good/Base/Bad Cases

- Good: deploy minimal runtime files to the actual install, restart gateway, let gateway spawn fake `hermes`/`codex`/`pi` workers, assert `task_runs` records each adapter, then restore config and restart again.
- Base: pytest captures `Popen` argv/env and real commands pass `--version`.
- Bad: calling `codex exec` / `pi --print` in a smoke test just to prove routing; that burns model quota and may mutate real work.
- Bad: running `python -c import hermes_cli...` from the development checkout and assuming the installed gateway sees the same files.

### 6. Tests Required

- Unit: route matrix covers `hermes`, `codex`, `pi` and explicitly excludes `claude-code` when quota is unavailable.
- Unit: `_spawn_agent_adapter()` expands `{command}`, `{workspace}`, `{prompt}`, `{context_window}`, `{reasoning_effort}` and injects Kanban env.
- Deployment smoke: record gateway PID before/after restart, smoke board slug, task ids, `task_runs.worker/adapter/outcome`, config restore check, and final gateway status.

### 7. Wrong vs Correct

#### Wrong

```text
run pytest
run codex --version
declare deployed gateway verified
```

This does not prove the launchd-managed gateway imported the changed files or can spawn agent adapters.

#### Correct

```text
copy changed runtime files into the actual install
restart ai.hermes.gateway
create temporary board + fake worker smoke
wait for gateway dispatcher to spawn hermes/codex/pi
assert task_runs worker/adapter/outcome
restore config + unset launchd env + delete board + restart gateway
```

This validates the real service path without spending model quota.

## Scenario: Kanban 到 Codex app-server 链路验证

### 1. Scope / Trigger

- Trigger: 调试或测试 `Kanban task -> profile worker -> Codex app-server session` 链路。
- 这条链路只在 dispatcher route 解析为 `agent_adapter=hermes` 且目标 profile 配置 `model.openai_runtime=codex_app_server` 时成立。
- 如果 route 解析为 `agent_adapter=codex`，测试的是外部 Codex agent adapter / `codex exec` 路径，不是 Hermes profile worker 内部的 Codex app-server runtime。

### 2. Signatures

- `kanban_workers.resolve_worker_route(lane_or_assignee, config) -> WorkerRoute`
- `kanban_db.dispatch_once(conn, ..., spawn_fn=None, board=None) -> DispatchResult`
- `kanban_db._default_spawn(task, workspace, *, board=None) -> Optional[int]`
- `agent.codex_runtime.run_codex_app_server_turn(...) -> dict`

### 3. Contracts

Hermes profile worker spawn contract:

```text
hermes -p <profile> --cli --accept-hooks [--toolsets ...] chat -q "work kanban task <task_id>"
```

`--cli` 是 worker 的最高优先级无头运行约束；dispatcher 同时必须从子进程环境中移除 `HERMES_TUI`，避免用户配置或父进程环境把无 TTY worker 送入 Ink TUI 后静默退出。

Required worker env:

```text
HERMES_HOME=<shared-root>/profiles/<profile>
HERMES_PROFILE=<profile>
HERMES_KANBAN_TASK=<task_id>
HERMES_KANBAN_RUN_ID=<current_run_id>       # when present
HERMES_KANBAN_CLAIM_LOCK=<claim_lock>      # when present
HERMES_KANBAN_BOARD=<board>
HERMES_KANBAN_DB=<board-db>
HERMES_KANBAN_WORKSPACES_ROOT=<board-workspaces>
HERMES_KANBAN_WORKSPACE=<workspace>
TERMINAL_CWD=<workspace>                   # only for absolute existing dirs
```

Codex app-server evidence contract:

```text
reviewer/logs/agent.log:
  conversation turn ... msg='work kanban task <task_id>'
  codex app-server thread started: id=<short> ... cwd=<workspace>

~/.codex/sessions/...<session_id>.jsonl:
  session_meta.payload.originator == "hermes"
  session_meta.payload.cwd == <workspace>
  event/message content contains "work kanban task <task_id>"
```

### 4. Validation & Error Matrix

- `WorkerRoute.worker == "hermes"` + profile runtime `codex_app_server` -> expected app-server session evidence.
- `WorkerRoute.worker == "codex"` -> do not expect reviewer `agent.log` app-server evidence; inspect adapter log/session instead.
- Missing profile directory -> `_default_spawn()` defers to CLI profile validation; spawn may fail with profile-not-found.
- Temporary `HERMES_HOME` without Hermes `openai-codex` auth -> worker can spawn but exits before app-server with credential error.
- Non-existent workspace -> do not set `TERMINAL_CWD`; worker should not inherit a bogus cwd override.

### 5. Good/Base/Bad Cases

- Good: test captures command/env and separately verifies real app-server evidence with a known session file.
- Base: dispatcher contract test uses stub `Popen`; no real model or Codex login required.
- Bad: claiming app-server is verified after only seeing `task_runs.outcome=completed`.
- Bad: creating a task assigned to a profile whose `primary_agent_adapter=codex` and then using that as evidence for Hermes profile worker app-server runtime.

### 6. Tests Required

- Dispatcher contract test: assert Hermes command includes `-p <profile> --cli --accept-hooks ... chat -q ...`; external adapter command includes the rich Kanban prompt with board/task/profile/adapter and complete/block commands.
- Env contract test: assert board DB/root, run id, claim lock, task id, profile, workspace, and `TERMINAL_CWD`，并断言子进程环境不存在 `HERMES_TUI`。
- Runtime regression tests: keep `tests/run_agent/test_codex_app_server_integration.py` and `tests/agent/transports/test_codex_app_server_session.py` green.
- Manual smoke: record task id, run id, Hermes session id, reviewer log lines, Codex session id, and JSONL `originator/cwd` metadata.

### 7. Wrong vs Correct

#### Wrong

```text
assignee=reviewer
reviewer/config.yaml kanban.agent_adapter.primary=codex
=> dispatch once
=> claim this verified reviewer profile Codex app-server runtime
```

This verifies the external Codex agent adapter route, not the Hermes profile worker route.

#### Correct

```text
resolve route first
assert route.worker == "hermes"
assert reviewer config has model.openai_runtime == "codex_app_server"
then dispatch and verify reviewer agent.log + ~/.codex/sessions JSONL
```

The route and runtime are separate contracts; both must be true before a Kanban card can be attributed to Codex app-server.
