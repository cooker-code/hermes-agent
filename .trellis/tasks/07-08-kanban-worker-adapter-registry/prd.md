# Add Kanban worker adapter registry for external lanes

## Goal

第二步把 dispatcher 从“固定 `hermes -p <assignee>`”升级为“先解析 lane，再选择 worker adapter”。目标是让 Kanban 原生支持 Hermes、Codex、Claude Code、Pi 等本地进程执行主体，同时保持统一的 claim、run、日志、超时、完成 / 阻塞回写契约。

## Current Flow

当前 dispatcher 的自动启动路径只有 Hermes profile lane；非 Hermes assignee 会被跳过，等待人工或外部进程自行拉取。

```mermaid
flowchart TD
  A["ready task"] --> B["读取 tasks.assignee"]
  B --> C{"profile_exists(assignee)?"}
  C -- "是" --> D["claim_task"]
  D --> E["resolve workspace / worktree"]
  E --> F["_default_spawn"]
  F --> G["hermes -p <assignee> chat -q ..."]
  G --> H["Hermes worker 执行任务"]
  H --> I["kanban_complete / kanban_block"]
  I --> J["task_runs / task_events / tasks"]
  C -- "否" --> K["skipped_nonspawnable"]
  K --> L["dispatcher 不启动；人工 / 外部 lane 自己 claim_task"]
```

## Target Flow For This Task

未来 dispatcher 不再把 `assignee` 直接等同为 Hermes profile。它先把 lane 解析为业务 profile 与实际 worker，再通过 adapter 统一启动和追踪。

```mermaid
flowchart TD
  A["ready task"] --> B["tasks.assignee = backend / code-engineer / data-engineer"]
  B --> C["LaneResolver"]
  C --> D["profile: 业务角色 / 规范 / skills / memory"]
  C --> E["worker: hermes / codex / claude-code / pi"]

  E --> F{"worker adapter"}
  F -- "hermes" --> G["HermesWorkerAdapter"]
  F -- "codex" --> H["CodexWorkerAdapter"]
  F -- "claude-code" --> I["ClaudeCodeWorkerAdapter"]
  F -- "pi" --> J["PiWorkerAdapter"]
  G --> M["claim_task"]
  H --> M
  I --> M
  J --> M

  M --> O["统一写入 task_runs: profile / worker / run_id / pid 或 external_run_id"]
  O --> P["worker 在隔离 workspace 执行"]
  P --> Q{"结果"}
  Q -- "完成" --> R["complete_task / kanban_complete"]
  Q -- "阻塞" --> S["block_task / kanban_block"]
  Q -- "崩溃 / 超时" --> T["dispatcher 回收 / 重试 / gave_up"]
  R --> U["task_events / logs / summaries"]
  S --> U
  T --> U
```

## Requirements

- 引入 lane 解析模型：`assignee` 是路由键，解析结果必须至少包含 `profile` 和 `worker`。
- 支持配置式 lane registry，例如 `kanban.lanes.<name>.profile` 与 `kanban.lanes.<name>.worker`。
- 支持从 profile `worker_policy.primary_worker` 推导默认 worker；显式 lane 配置优先于 profile policy。
- 引入 worker adapter registry，首个 adapter 必须覆盖当前 Hermes 行为，保持 `hermes -p <profile>` 兼容。
- 外部 worker adapter 必须共用 Kanban 生命周期契约：claim、run id、workspace、board、heartbeat、complete/block、timeout/crash 记录。
- `task_runs` 或等价运行记录必须能区分业务 profile 与实际 worker，避免把 `profile=code-engineer` 误当成 `worker=codex`。
- Codex / Claude Code / Pi adapter 的输出不能直接成为任务完成信号；必须通过 lifecycle adapter 回写完成或阻塞。
- manual lane 不作为独立 worker adapter；它是 Lane routing 的 `spawn_mode=manual`，表示 dispatcher 不自动 spawn。
- 现有未配置用户必须保持当前行为：`assignee` 是已安装 profile 时仍启动 `hermes -p <assignee>`。
- 非 spawnable lane 不应造成 dispatcher crash loop。
- Dashboard 和 diagnostics 应显示 lane 解析结果和不可 spawn 原因。

## Dependency And Sequencing

本任务依赖 `07-08-kanban-profile-worker-policy` 的结果：

- 上一个任务负责让 `profile.yaml`、`ProfileInfo`、`/profiles`、`/board` 能读写和展示 `worker_policy`。
- 本任务负责把这些 metadata 变成真实调度决策：`assignee -> lane -> profile + worker -> adapter`。

实施顺序建议：

- **实现顺序必须先做 `07-08-kanban-profile-worker-policy`，再做本任务。**
- 原因：本任务会改同一批关键文件，包括 `hermes_cli/profiles.py`、`plugins/kanban/dashboard/plugin_api.py`、`plugins/kanban/dashboard/dist/index.js` 和 dashboard 测试；如果两个代码任务同时做，API shape、UI 字段、测试断言会互相踩。
- 可以并行的只有本任务的 `design.md / implement.md` 设计工作；真正代码实现不应早于上一个任务完成并通过测试。
- 若必须拆人并行，本任务只能先做不落地的 adapter 设计草稿，不能先改 dispatcher、dashboard API 或 UI bundle。

## UI Scope

本任务的 UI 改动仍只发生在 Kanban dashboard plugin，不改桌面 Profile rail、TUI 或全局 profile 管理页。

### 1. Kanban 设置面板增加 Lane / Worker routing 配置

位置：`plugins/kanban/dashboard/dist/index.js` 的 `OrchestrationPanel`。

在上一个任务新增的 `Profile routing & workers` 基础上，本任务再增加 `Lane routing` 或 `Worker adapters` 区域，用来编辑真实调度 lane：

- `Lane key`：任务里的 `assignee` / lane 名称，例如 `backend`、`code-engineer`。
- `Business profile`：实际加载规范、skills、memory 的 Hermes profile。
- `Worker adapter`：`hermes`、`codex`、`claude-code`、`pi`。
- `Enabled`：关闭后 dispatcher 不自动 spawn，并在 diagnostics 里说明原因。
- `Spawn mode`：`auto` / `manual`；manual 是 lane 启动模式，不是 worker adapter。
- `Notes` 或 `usage`：短说明，帮助人工知道什么时候选择该 lane。

交互边界：

- 保存到 `config.yaml` 的 `kanban.lanes`，不是写入 `.env`。
- UI 必须区分 `profile worker_policy` 和 `kanban.lanes`：前者是默认偏好，后者是真实调度覆盖。
- 如果 lane 配置显式指定 worker，UI 必须显示 `source: lane config`；如果来自 profile policy，显示 `source: profile policy`；如果回退到旧行为，显示 `source: legacy hermes profile`。

### 2. Board toolbar 增加 Worker filter

位置：`plugins/kanban/dashboard/dist/index.js` 的 `BoardToolbar`。

上一个任务不新增 worker filter，因为 worker 只是 metadata。本任务开始 worker 有真实调度语义，所以 toolbar 需要在 `Assignee` 旁边增加 `Worker` 下拉：

- `All workers`
- `hermes`
- `codex`
- `claude-code`
- `pi`
- 以及后续 adapter registry 暴露的其它 worker id

过滤语义：

- `Assignee` 过滤业务 lane / profile。
- `Worker` 过滤实际执行主体。
- 两个过滤器可以同时生效。

### 3. Task card 和 drawer 显示解析后的 route

位置：

- `plugins/kanban/dashboard/dist/index.js` 的 `TaskCard`
- `plugins/kanban/dashboard/dist/index.js` 的 `TaskDrawerBody`
- `plugins/kanban/dashboard/dist/index.js` 的 `RunHistorySection`

展示要求：

- 卡片 assignee 旁边显示实际 worker badge，例如 `@backend · codex`。
- tooltip 或 drawer meta 显示完整 route：`lane`、`profile`、`worker`、`adapter`、`source`、`spawnable`、`reason`。
- Run history 不再只显示 `profile / pid`，还要显示 `worker`、`adapter`、`external_run_id` 或 `worker_pid`。
- `manual` lane 的卡片要显示 not auto-spawned 状态，不显示为错误。

### 4. Diagnostics 和 Dispatch preview 显示 worker 决策

位置：

- `plugins/kanban/dashboard/dist/index.js` 的 diagnostics / attention bar 区域
- `POST /api/plugins/kanban/dispatch?dry_run=true` 的 dashboard 展示结果

展示要求：

- 不可 spawn 的原因要能区分：未知 lane、adapter 未启用、adapter 缺少本地命令、manual lane、profile 不存在。
- dry-run 结果需要展示每个候选任务会使用的 `profile / worker / adapter / source`。
- 失败时不要只显示 `skipped_nonspawnable`，要显示可操作原因。

### 5. API contract

- `GET /api/plugins/kanban/worker-adapters`：返回已注册 adapter、是否可用、不可用原因、是否支持 auto spawn、是否支持 external_run_id。
- `GET /api/plugins/kanban/lanes`：返回解析后的 lane registry，包括显式配置、profile policy fallback、legacy fallback。
- `PUT /api/plugins/kanban/lanes`：保存 `kanban.lanes` 配置；必须校验 profile 存在、worker adapter 存在、manual/auto 合法。
- `GET /api/plugins/kanban/board`：每个 task 增加 `route`，board 顶层增加 `workers` filter list。保留现有 `assignees: string[]`。
- `GET /api/plugins/kanban/tasks/{id}`：task detail 和 `runs` 返回 `worker`、`adapter`、`external_run_id`、`route_source`。
- `POST /api/plugins/kanban/dispatch?dry_run=true`：返回 route 决策，不只返回 spawned/skipped id。

## Worker Registration Model

注册要分三层，避免把“可执行器类型”“业务 lane”“单次运行”混在一起：

1. **Worker adapter catalog**：系统/插件注册的执行器类型，例如 `hermes`、`codex`、`claude-code`、`pi`。这是能力目录，大部分字段由代码或插件提供。
2. **Worker adapter config**：用户对某个 adapter 的本机配置，例如是否启用、命令路径、并发上限、超时。写入 `config.yaml`，不写 `.env`；密钥只保存引用名或环境变量名，不保存密钥值。
3. **Lane registry**：把 Kanban 的 `assignee` / lane 映射到业务 profile 和实际 worker。真正影响 dispatcher 调度的是这一层。

字段规模要按“谁填写”理解：

- 普通用户主要填写 `kanban.lanes.<lane>`：`profile`、`worker`、`spawn_mode`、`workspace_kind`。
- 高级用户才填写 `kanban.worker_adapters.<id>`：命令、并发、超时、凭据引用等。
- `worker adapter catalog` 大多由 Hermes 内置代码或插件提供，不要求用户手写。
- `runtime route` 是 dispatcher 每次解析出来的只读结果，不是用户配置。

### Worker adapter catalog fields

这些字段由内置代码或插件注册，作为 `/worker-adapters` 的只读主体：

| 字段 | 谁维护 | 解释 |
| --- | --- | --- |
| `id` | 代码 / 插件 | 稳定机器 ID，例如 `hermes`、`codex`、`claude-code`、`pi`。配置和 task run 都引用这个 ID。 |
| `display_name` | 代码 / 插件 | UI 展示名，例如 `Codex CLI`。只用于展示，不参与路由。 |
| `kind` | 代码 / 插件 | 执行类型。当前保留 `local_process`，表示本机启动进程。 |
| `description` | 代码 / 插件 | 说明该 worker 适合什么任务，显示在 dashboard。 |
| `enabled_by_default` | 代码 / 插件 | 默认是否启用。`hermes` 应默认启用；外部 worker 通常需要 availability probe 通过才算可用。 |
| `spawn_modes` | 代码 / 插件 | 支持 `auto` / `manual` 哪些模式。它约束 Lane routing 里的 `spawn_mode`。 |
| `capabilities` | 代码 / 插件 | 能力声明，例如是否支持自动启动、manual 模式、心跳、PID 追踪、external run id、回收、打断、隔离 workspace、日志流。 |
| `availability_probe` | 代码 / 插件 | 如何检查可用性，例如 `shutil.which("codex")`、远端健康检查、插件状态检查。 |
| `availability` | 运行时 | probe 的当前结果：`available` 和 `reason`。例如 `codex command not found`。 |
| `credential_requirements` | 代码 / 插件 | 需要的凭据引用，例如 `env:CODEX_AUTH_TOKEN`。这里只能声明引用，不能保存密钥。 |
| `default_timeout_seconds` | 代码 / 插件 | 默认最大运行时长，lane 或 task 可以覆盖。 |
| `default_heartbeat_seconds` | 代码 / 插件 | 默认心跳周期；不支持心跳时为空。 |
| `failure_policy` | 代码 / 插件 | 失败分类规则：退出码、超时、不可用、远端失败是否进入 retry / circuit breaker。 |

### Worker adapter config fields

这些字段由用户在 dashboard 或 `config.yaml` 配置，用来覆盖 adapter 默认行为：

```yaml
kanban:
  worker_adapters:
    codex:
      enabled: true
      command: codex
      argv_template:
        - codex
        - exec
        - "--cwd"
        - "{workspace}"
        - "{prompt}"
      max_parallel: 2
      timeout_seconds: 7200
      heartbeat_seconds: 30
      credential_refs:
        - env:CODEX_AUTH_TOKEN
      env:
        CODEX_PROFILE: default
      notes: "Use for code-heavy implementation lanes."
```

字段说明：

| 字段 | 谁填写 | 解释 |
| --- | --- | --- |
| `enabled` | 用户 | 是否允许 dispatcher 使用该 adapter。关闭后 lane 解析仍能看到该 worker，但 `spawnable=false`。 |
| `command` | 用户 | 本地命令名或绝对路径，用于 availability probe 和 spawn。例如 `codex`、`claude`。 |
| `argv_template` | 高级用户 | 覆盖默认启动命令。占位符必须是受控集合，例如 `{task_id}`、`{board}`、`{workspace}`、`{prompt}`，避免任意模板注入。 |
| `max_parallel` | 用户 | 该 adapter 全局并发上限，例如最多同时跑 2 个 Codex worker。 |
| `timeout_seconds` | 用户 | 该 adapter 默认运行超时，lane 或 task 可覆盖。 |
| `heartbeat_seconds` | 用户 | 心跳间隔；adapter 不支持心跳时忽略。 |
| `credential_refs` | 用户 | 凭据引用列表，例如 `env:CODEX_AUTH_TOKEN`。不保存真实密钥。 |
| `env` | 用户 | 传给 worker 进程的非敏感环境变量；敏感值仍走 `.env` 或系统凭据。 |
| `notes` | 用户 | 人工说明，只用于 dashboard 展示。 |

### Lane registry fields

这些字段是 UI 里最关键的“注册 worker 到 Kanban lane”的信息：

```yaml
kanban:
  lanes:
    backend:
      enabled: true
      profile: backend
      worker: codex
      spawn_mode: auto
      workspace_kind: worktree
      max_parallel: 1
      timeout_seconds: 7200
      notes: "Backend implementation lane; uses backend profile context, executed by Codex."
```

字段说明：

| 字段 | 谁填写 | 解释 |
| --- | --- | --- |
| `lane_key` | 用户 / UI key | 配置对象的 key，对应任务 `assignee`，例如 `backend`。不重复存成字段也可以，但 API 返回时应显式带上。 |
| `enabled` | 用户 | 关闭后不自动 spawn，并在 diagnostics 中显示 disabled 原因。任务不会因此失败。 |
| `profile` | 用户 | 业务 profile，决定规范、skills、memory、上下文。它不等于实际 worker。 |
| `worker` | 用户 | 实际执行器 adapter id，例如 `hermes` / `codex` / `claude-code` / `pi`。 |
| `spawn_mode` | 用户 | `auto` 或 `manual`。`auto` 由 dispatcher 启动；`manual` 等人工或外部 worker 自己 claim。 |
| `workspace_kind` | 用户 | lane 默认工作区策略：`scratch`、`worktree`、`dir`。task 创建时可以覆盖。 |
| `max_parallel` | 用户 | 该 lane 的并发上限，可覆盖 adapter 全局并发。 |
| `timeout_seconds` | 用户 | 该 lane 的运行超时，可覆盖 adapter 默认值；task 自己的 `max_runtime_seconds` 仍可作为更细粒度覆盖。 |
| `notes` | 用户 | 人工说明，显示在 dashboard。 |

不应放进 lane registry：

- profile 的业务说明：继续放在 `profile.yaml.description`。
- profile 的默认 worker 偏好：继续放在 `profile.yaml.worker_policy`。
- 密钥明文：只能放在 `.env` 或系统凭据，lane 里只保存引用。
- 单次运行字段：`worker_pid`、`external_run_id`、`claim_lock`、`started_at` 这类只写入 `task_runs`。

### Runtime route fields

每次 dispatch 解析后，应该写入或返回一个只读 route 对象，供 dry-run、board、drawer 和 run history 使用：

| 字段 | 谁产生 | 解释 |
| --- | --- | --- |
| `lane` | resolver | 原始 assignee / lane key。 |
| `profile` | resolver | 解析出的业务 profile。 |
| `worker` | resolver | 解析出的 worker id。 |
| `adapter` | resolver | 实际 adapter id，通常等于 worker，也允许以后一个 worker 映射到插件 adapter。 |
| `route_source` | resolver | 决策来源：`lane_config`、`profile_policy`、`legacy_hermes_profile`。 |
| `spawnable` | resolver | 是否可自动启动。`manual` lane、adapter 不可用、profile 缺失都应是 false。 |
| `reason` | resolver | 不可启动、降级或等待人工的原因，给 diagnostics 和 UI 使用。 |
| `spawn_mode` | resolver | `auto` / `manual`。 |
| `availability` | adapter probe | adapter 可用性摘要。 |

## Storage Model

这些配置不全部进 SQLite。建议边界如下：

| 数据 | 存储位置 | 原因 |
| --- | --- | --- |
| Worker adapter catalog | 代码 / 插件注册表 | 这是能力定义，随 Hermes 或插件版本发布，不是用户运行数据。 |
| Worker adapter config | `config.yaml` 的 `kanban.worker_adapters` | 用户配置，适合人工编辑、dashboard 保存、随 profile 配置迁移。 |
| Lane registry | `config.yaml` 的 `kanban.lanes` | 调度配置，不是任务运行状态；不应进 `kanban.db`。 |
| Profile worker policy | `profile.yaml` 的 `worker_policy` | profile 自身默认偏好，属于 profile 元数据。 |
| Board 默认工作目录 | 每个 board 的 `board.json.default_workdir` | board 展示和项目锚点元数据，当前代码已经这么维护。 |
| Task workspace 选择 | SQLite `tasks.workspace_kind` / `tasks.workspace_path` | 单个任务的运行参数，必须跟 task 一起持久化。 |
| Run 实际 worker 信息 | SQLite `task_runs` 新增字段或 metadata | 单次运行事实，例如 `worker`、`adapter`、`external_run_id`、`worker_pid`。 |
| Events / diagnostics | SQLite `task_events` / 派生 diagnostics | 运行历史和可诊断事实。 |

结论：长期配置放 `config.yaml` / `profile.yaml` / `board.json`，运行事实放 Kanban SQLite（`kanban.db`）。SQLite 继续负责 task / run / event，不负责维护 worker registry 主配置。

## Workspace And Worktree Settings

当前代码已经有 workspace 模型，字段在 SQLite `tasks` 表：

- `workspace_kind`：`scratch`、`worktree`、`dir`。
- `workspace_path`：具体路径；`scratch` 可空，`dir` 必填绝对路径，`worktree` 可填 repo root 或目标 worktree path。
- `branch_name`：只允许 `workspace_kind=worktree` 时使用；为空时默认 `wt/<task-id>`。

现有入口：

- Dashboard 创建任务：`POST /api/plugins/kanban/tasks` 已接受 `workspace_kind` 和 `workspace_path`。
- Dashboard UI：Inline create 已有 workspace kind / path 控件。
- CLI / kernel：`create_task(..., workspace_kind=..., workspace_path=...)`。
- Board 默认目录：`create_board(..., default_workdir=...)` / `board.json.default_workdir`。

Worktree 不是一个全局开关，而是通过 `workspace_kind=worktree` 选择：

- 任务级：创建任务时直接设 `workspace_kind=worktree`。
- lane 级：本任务新增 `kanban.lanes.<lane>.workspace_kind=worktree` 作为该 lane 的默认值。
- board 级：`board.json.default_workdir` 提供 worktree 锚点。若 task/lane 选择 `worktree` 且没有 `workspace_path`，dispatcher 使用 `default_workdir` 所在 git repo，创建 `<repo>/.worktrees/<task-id>`。

优先级建议：

1. task 显式 `workspace_kind` / `workspace_path`。
2. lane 默认 `workspace_kind` / workspace 配置。
3. board `default_workdir` 仅作为 `dir` / `worktree` 的路径锚点，不让 `scratch` 继承。
4. 没有任何配置时默认 `scratch`。

安全边界：

- `dir` 和显式 `workspace_path` 必须是绝对路径。
- `worktree` 没有 path 时，board `default_workdir` 必须是绝对路径且在 git repo 内。
- `scratch` workspace 位于 Kanban 管理目录，完成后可清理；`dir` / `worktree` 不自动删除。

## Acceptance Criteria

- [ ] 不配置 `kanban.lanes` 且 assignee 是已安装 Hermes profile 时，现有 Hermes profile lane 调度行为不变。
- [ ] 不配置 `kanban.lanes` 但 profile 带 `worker_policy.primary_worker` 时，resolver 能读到该默认 worker；若该 worker 未启用，必须安全回退或进入明确 diagnostics，不 crash。
- [ ] 配置 `kanban.lanes.backend.profile=backend`、`worker=codex` 后，dispatcher 选择 Codex adapter，而不是 `_default_spawn()`。
- [ ] 显式 `kanban.lanes` 优先级高于 profile `worker_policy`；profile `worker_policy` 优先级高于 legacy `hermes -p <assignee>` 回退。
- [ ] Hermes adapter 的命令、环境变量、日志、workspace pinning 与当前 `_default_spawn()` 等价。
- [ ] external adapter 创建的 run 能记录 `profile`、`worker`、`adapter`、`external_run_id` 或 `worker_pid`，并能在 dashboard task detail / runs API 中查看。
- [ ] 需要数据库迁移时，旧 `task_runs` 数据可读；旧 run 缺少 worker 字段时 dashboard 显示为 `hermes` 或 `unknown`，不能 500。
- [ ] worker adapter spawn 失败、进程崩溃、超时都进入现有失败计数和 circuit breaker，并写入可诊断 event。
- [ ] manual lane 不自动 spawn，且 diagnostics 能说明 `manual lane is not auto-spawned`；该状态不计为失败。
- [ ] review column dispatch 也走同一 resolver / adapter，不复制一套逻辑。
- [ ] `kanban dispatch --dry-run --json` 能显示将使用的 `lane`、`profile`、`worker`、`adapter`、`route_source`、`spawnable`、`reason`。
- [ ] `POST /api/plugins/kanban/dispatch?dry_run=true` 返回同样的 route 决策，dashboard 能展示 dispatch preview。
- [ ] `GET /api/plugins/kanban/worker-adapters` 返回 adapter availability；本地缺少 Codex / Claude Code / Pi 命令时返回不可用原因，不影响 Hermes adapter。
- [ ] `GET /api/plugins/kanban/lanes` 和 `PUT /api/plugins/kanban/lanes` 能读写 `kanban.lanes`，并校验 profile / worker / spawn mode。
- [ ] `GET /api/plugins/kanban/board` 保留 `assignees: string[]`，新增 `workers` filter list，且每个 task 增加 `route` 字段。
- [ ] Kanban dashboard `OrchestrationPanel` 出现 `Lane routing` / `Worker adapters` 配置区，能编辑 lane key、business profile、worker adapter、enabled、spawn mode。
- [ ] Kanban dashboard `BoardToolbar` 在 `Assignee` 旁边新增 `Worker` filter，且和 assignee / tenant / search 可组合过滤。
- [ ] `TaskCard` 显示 `@assignee · worker`；drawer meta 显示完整 route；Run history 显示 worker / adapter / external id。
- [ ] diagnostics / attention bar 能显示未知 lane、adapter 不可用、manual lane、profile 缺失等原因，并给出可操作提示。
- [ ] 批量 reassign、单卡 assignee 编辑、reclaim/reassign recovery 不被 worker route 改动破坏；reassign 后 route 会重新解析。
- [ ] 相关 `kanban_db`、gateway dispatcher、dashboard API、dashboard bundle、diagnostics、worker spawn 测试通过。

## Notes

- 这个任务是复杂任务。开始实现前需要补 `design.md` 和 `implement.md`，重点写清 schema 兼容、adapter 失败语义、外部 worker 的权限边界、以及如何避免双层 Codex / Hermes 嵌套调度。
