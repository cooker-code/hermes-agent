# Design: Kanban worker adapter registry for external lanes

## Scope

本任务把 Kanban dispatcher 的路由层从“assignee 必须是 Hermes profile”升级为“assignee 是 lane key，lane 解析出业务 profile 和实际 worker adapter”。实现必须保留旧行为：未配置 `kanban.lanes` 时，已安装 Hermes profile 仍按 `hermes -p <assignee> chat -q ...` 自动启动。

本任务不把 Codex / Claude Code / Pi 的输出直接当作完成信号。所有自动 worker 仍必须通过现有 Kanban 生命周期工具或等价 adapter 回写 `complete` / `block`。外部 worker 的第一版启动可以只写出清晰的不可用或手动等待原因；Hermes adapter 是唯一必须完整自动 spawn 的 adapter。

## Owners And Boundaries

- `hermes_cli/kanban_db.py` 继续拥有 task、run、event、claim、timeout、crash、spawn failure 和 dispatcher 状态转换。
- 新增 worker route / adapter helper 放在后端 Kanban 层，供 dispatcher、dashboard API、dry-run 和 diagnostics 共享，不让前端或 endpoint 自己重算。
- `config.yaml` 的 `kanban.worker_adapters` 和 `kanban.lanes` 是用户行为配置；不新增用户可见 `HERMES_*` 环境变量。
- `profile.yaml.worker_policy` 只作为 lane fallback，不直接改变 worker 可用性。
- SQLite 只存单次运行事实：`task_runs.worker`、`adapter`、`external_run_id`、`route_source`；长期 registry/config 不进 DB。

## Data Flow

```text
tasks.assignee
  -> LaneResolver
  -> Route(lane, profile, worker, adapter, source, spawn_mode, spawnable, reason)
  -> WorkerAdapterRegistry
  -> dispatch claim
  -> task_runs route fields
  -> spawn / manual wait / spawn failure
  -> task_events + dashboard API + dry-run preview
```

解析优先级：

1. 显式 `kanban.lanes.<lane>`，包括 `profile`、`worker`、`enabled`、`spawn_mode`、`workspace_kind`。
2. 已安装 profile 的 `worker_policy.primary_worker`。
3. 旧行为：assignee 是已安装 profile 时，`profile=assignee`、`worker=hermes`、`route_source=legacy_hermes_profile`。

如果显式 lane 关闭、profile 缺失、adapter 未注册、adapter 被配置关闭、adapter availability probe 失败或 `spawn_mode=manual`，route 返回 `spawnable=false` 和可操作 `reason`，dispatcher 不 crash。

## Worker Adapter Catalog

第一版内置 catalog：

| id | kind | auto spawn | default enabled | probe |
| --- | --- | --- | --- | --- |
| `hermes` | `local_process` | yes | yes | 使用现有 `_resolve_hermes_argv()` |
| `codex` | `local_process` | yes | no | `shutil.which(command or "codex")` |
| `claude-code` | `local_process` | yes | no | `shutil.which(command or "claude")` |
| `pi` | `local_process` | yes | no | `shutil.which(command or "pi")` |

只有 `hermes` adapter 在本任务内完整复用现有 `_default_spawn()`。其它自动 adapter 在 route 上可见，但未配置或不可用时给出明确 reason；若用户显式启用且命令存在，第一版仍通过 adapter registry 的受控 argv template 启动，并要求 worker 自己回写 Kanban 生命周期。命令模板占位符只允许 `{command}`、`{task_id}`、`{profile}`、`{lane}`、`{workspace}`、`{board}`、`{prompt}`、`{context_window}`、`{reasoning_effort}`，避免任意模板执行。`context_window` / `reasoning_effort` 同时作为环境变量 `HERMES_KANBAN_CONTEXT_WINDOW` / `HERMES_KANBAN_REASONING_EFFORT` 传给外部 worker。

`manual` 不再是独立 worker adapter；它只是 Lane routing 的 `spawn_mode`。当前 catalog 只保留本地进程 adapter：`hermes`、`codex`、`claude-code`、`pi`。远程服务类 worker 需要未来有真实插件/服务集成后再注册，不在本任务内预置空 adapter。

## Runtime Route Contract

API / dry-run / task payload 的 `route` 字段：

```json
{
  "lane": "backend",
  "profile": "code-engineer",
  "worker": "codex",
  "adapter": "codex",
  "route_source": "lane_config",
  "spawn_mode": "auto",
  "spawnable": false,
  "reason": "worker adapter codex is disabled",
  "availability": {"available": false, "reason": "worker adapter codex is disabled"}
}
```

`route_source` 取值：

- `lane_config`
- `profile_policy`
- `legacy_hermes_profile`
- `unresolved`

## SQLite Compatibility

`task_runs` additive columns：

- `worker TEXT`
- `adapter TEXT`
- `external_run_id TEXT`
- `route_source TEXT`

旧 DB 通过 `_migrate_add_optional_columns()` 增列。`Run.from_row()` 必须兼容旧行缺字段。旧 run 没有 worker 时，API 展示 fallback 为 `worker = profile or "unknown"`，`adapter = "hermes"` 仅在 profile 看起来是旧 Hermes profile 时作为展示回退，不修改历史行。

claim 发生时把 route 字段写入 `task_runs`，并在 `claimed` event payload 里包含 route。`_set_worker_pid()` 仍负责写 PID。外部 service 可通过新增 helper 记录 `external_run_id`。

## Dispatcher Semantics

ready 和 review dispatch 使用同一个 route resolver：

- `spawnable=true` 且 `spawn_mode=auto`：claim 并调用对应 adapter。
- `spawn_mode=manual`：不 claim，不计失败，进入 skipped/manual route 列表，并写可诊断 event。
- route 不可用：不 claim，不计失败，进入 skipped_nonspawnable，并写 reason event。
- spawn 失败：沿用 `_record_spawn_failure()`、failure counter、auto-block 和 run closure。

Hermes adapter spawn 与旧 `_default_spawn()` 等价，只是使用 `route.profile` 作为 `hermes -p` 参数，而不是原始 lane key。为了兼容旧 spawn_fn 测试，默认 spawn_fn 仍支持 `(task, workspace)` / `(task, workspace, board=...)`；真实 adapter 路径使用内部 adapter spawn wrapper。

## API Contracts

- `GET /api/plugins/kanban/worker-adapters` 返回 adapter catalog + config + availability。
- `GET /api/plugins/kanban/lanes` 返回配置 lane 和 profile-policy / legacy fallback 的解析结果。
- `PUT /api/plugins/kanban/lanes` 校验 profile、worker、spawn mode 后写入 `config.yaml` 的 `kanban.lanes`。
- `GET /api/plugins/kanban/board` 保留 `assignees: string[]`，新增 `workers: string[]`，每个 task 增加 `route`。
- `GET /api/plugins/kanban/tasks/{id}` task 和 runs 返回 route / worker / adapter / external id。
- `POST /api/plugins/kanban/dispatch?dry_run=true` 返回 `routes` 预览，包含每个候选任务的 route 决策。

## Frontend Contracts

Dashboard bundle 继续在 `plugins/kanban/dashboard/dist/index.js` 维护：

- `OrchestrationPanel` 顺序为 Lane routing / Profile routing & workers / Worker adapters。Lane worker 下拉只来自 adapter catalog；Worker adapters 读写 `/worker-adapters`，可保存 enabled、command、argv_template、context_window、reasoning_effort；不展示无配置价值的 Where it is used / Availability 列。
- `BoardToolbar` 在 Assignee 旁增加 Worker filter，过滤 `task.route.worker`。
- `TaskCard` 显示 `@assignee · worker`；manual lane 显示 not auto-spawned，不当成错误。
- Drawer meta 显示 route 明细；Run history 显示 worker、adapter、external_run_id。
- Dispatch dry-run preview 展示 route source 和不可 spawn reason。

## Validation

后端测试覆盖 resolver 优先级、manual lane、unknown profile、disabled adapter、Hermes legacy 回退、run 字段迁移、dry-run route payload、dashboard lanes API。现有 dispatcher dry-run / spawn / review 测试必须保持通过。

## Rollback

因为 DB 迁移仅增 nullable 列，回退代码后旧版本会忽略新列。`config.yaml` 中的 `kanban.lanes` / `kanban.worker_adapters` 对旧版本是无害未知配置。若外部 adapter 行为出问题，可只禁用对应 adapter 或 lane，不影响 legacy Hermes profile dispatch。
