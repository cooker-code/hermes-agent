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
- profile / worker / adapter 信息（后续 worker adapter registry）
- started/ended/outcome
- heartbeat 和错误事件

Dashboard、diagnostics 和 CLI dry-run 应从同一生命周期数据解释状态，不各自猜测。

## Scenario: Kanban 到 Codex app-server 链路验证

### 1. Scope / Trigger

- Trigger: 调试或测试 `Kanban task -> profile worker -> Codex app-server session` 链路。
- 这条链路只在 dispatcher route 解析为 `worker=hermes` 且目标 profile 配置 `model.openai_runtime=codex_app_server` 时成立。
- 如果 route 解析为 `worker=codex`，测试的是外部 Codex worker adapter / `codex exec` 路径，不是 Hermes profile worker 内部的 Codex app-server runtime。

### 2. Signatures

- `kanban_workers.resolve_worker_route(lane_or_assignee, config) -> WorkerRoute`
- `kanban_db.dispatch_once(conn, ..., spawn_fn=None, board=None) -> DispatchResult`
- `kanban_db._default_spawn(task, workspace, *, board=None) -> Optional[int]`
- `agent.codex_runtime.run_codex_app_server_turn(...) -> dict`

### 3. Contracts

Hermes profile worker spawn contract:

```text
hermes -p <profile> --accept-hooks [--toolsets ...] chat -q "work kanban task <task_id>"
```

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
- Bad: creating a task assigned to a profile whose `primary_worker=codex` and then using that as evidence for Hermes profile worker app-server runtime.

### 6. Tests Required

- Dispatcher contract test: assert command includes `-p <profile> chat -q "work kanban task <id>"`.
- Env contract test: assert board DB/root, run id, claim lock, task id, profile, workspace, and `TERMINAL_CWD`.
- Runtime regression tests: keep `tests/run_agent/test_codex_app_server_integration.py` and `tests/agent/transports/test_codex_app_server_session.py` green.
- Manual smoke: record task id, run id, Hermes session id, reviewer log lines, Codex session id, and JSONL `originator/cwd` metadata.

### 7. Wrong vs Correct

#### Wrong

```text
assignee=reviewer
reviewer.worker_policy.primary_worker=codex
=> dispatch once
=> claim this verified reviewer profile Codex app-server runtime
```

This verifies the external Codex worker adapter route, not the Hermes profile worker route.

#### Correct

```text
resolve route first
assert route.worker == "hermes"
assert reviewer config has model.openai_runtime == "codex_app_server"
then dispatch and verify reviewer agent.log + ~/.codex/sessions JSONL
```

The route and runtime are separate contracts; both must be true before a Kanban card can be attributed to Codex app-server.
