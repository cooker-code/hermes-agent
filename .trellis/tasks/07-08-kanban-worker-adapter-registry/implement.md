# Implementation plan: Kanban worker adapter registry for external lanes

## Preconditions

- 前置 commit `49605405f feat(kanban): 增加 profile worker policy 元数据` 已在当前分支，profile metadata API / UI / 测试已经存在。
- 本任务开始实现前执行 `python3 ./.trellis/scripts/task.py start 07-08-kanban-worker-adapter-registry`，使 Trellis current task 指向本任务。
- 不改 core model tool schema；新增能力走 Kanban dispatcher / dashboard API / config。

## Ordered Steps

1. Worker route model
   - 新增或扩展 Kanban 后端 helper，定义 adapter catalog、adapter config normalization、lane config normalization、runtime route dataclass。
   - 实现 resolver 优先级：lane config > profile worker policy > legacy Hermes profile > unresolved。
   - 实现 adapter availability probe 和 reason 分类：manual lane、profile missing、adapter disabled、command missing、unknown lane。

2. Run schema compatibility
   - 给 `task_runs` 增加 `worker`、`adapter`、`external_run_id`、`route_source` nullable 列。
   - 扩展 `Run` dataclass / `_run_dict()` / old-row fallback。
   - claim ready/review 时写入 route 字段和 claimed event route payload。

3. Dispatcher integration
   - ready 和 review 都先解析 route，再决定 claim/spawn/skip。
   - Hermes route 复用 `_default_spawn()`；非 Hermes local_process adapter 走受控 argv template；manual / unavailable route 不 claim、不计失败。
   - dry-run `DispatchResult` 增加 route previews，`skipped_nonspawnable` 保持旧 list 兼容。
   - `has_spawnable_ready()` / `has_spawnable_review()` 改为 route-aware。

4. Config and API
   - 增加 `GET /worker-adapters`、`GET /lanes`、`PUT /lanes`。
   - `PUT /lanes` 校验 worker adapter、spawn mode、profile 存在；写 `config.yaml` 的 `kanban.lanes`。
   - `/board` 每个 task 增加 `route`，顶层新增 `workers`。
   - `/tasks/{id}` run history 返回 worker / adapter / external id。
   - `/dispatch?dry_run=true` 返回 route preview。

5. Dashboard bundle
   - `BoardToolbar` 增加 Worker filter，并组合 assignee / tenant / search 过滤。
   - `TaskCard` 和 drawer 展示 route worker/source/spawnable/reason。
   - `RunHistorySection` 展示 worker、adapter、external_run_id。
   - `OrchestrationPanel` 增加 Lane routing / Worker adapters 区域。
   - 增加 bundle 字符串断言，避免 UI 区块丢失。

6. Tests
   - 新增 `tests/hermes_cli/test_kanban_worker_routes.py` 覆盖 resolver、adapter catalog、manual lane、legacy fallback。
   - 扩展 `tests/hermes_cli/test_kanban_db.py` 或核心 Kanban 测试覆盖 dispatch dry-run、spawn、review route、run 字段迁移。
   - 扩展 `tests/plugins/test_kanban_dashboard_plugin.py` 覆盖 `/worker-adapters`、`/lanes`、`/board.route`、`/dispatch` routes、bundle strings。

## Validation Commands

```bash
scripts/run_tests.sh tests/hermes_cli/test_kanban_worker_routes.py -q
scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q -k "dispatch_dry_run or dispatch_promotes_ready_and_spawns or dispatch_review_dry_run or worker_route"
scripts/run_tests.sh tests/plugins/test_kanban_dashboard_plugin.py -q
scripts/run_tests.sh tests/plugins/test_kanban_worker_runs.py -q
python3 -m py_compile hermes_cli/kanban_db.py plugins/kanban/dashboard/plugin_api.py
```

## Risk Points

- 不要把 `profile.worker_policy.primary_worker` 直接当成可 spawn 权限；必须通过 adapter availability 和 config。
- 不要把 manual lane 写成 failure；它是正常等待外部 claim。
- 不要让 ready 和 review dispatch 分叉实现 route 逻辑。
- 不要把密钥写进 `config.yaml`；只能保存 credential refs。
- 不要改变 `assignees: string[]` shape。

## Review Gates

- Gate 1: route resolver 单测通过后再改 dispatcher。
- Gate 2: dispatcher ready/review 定向测试通过后再改 dashboard API。
- Gate 3: API 测试通过后再改 bundle。
- Gate 4: 全部定向测试通过后才能声明完成。

## UI Acceptance Criteria

本任务不能只用后端测试验收，还必须从 Kanban dashboard 的用户可见界面证明新增能力可见、可配置、可诊断。

### User-visible changes

| 位置 | 用户应看到 | 通过标准 |
| --- | --- | --- |
| Board toolbar | 新增 `Worker` 下拉筛选 | 与 `Assignee` 并列；默认 `All workers`；可选项来自 Worker adapters catalog：`hermes`、`codex`、`claude-code`、`pi` |
| Task card | assignee 旁显示实际 worker | 例如 `@backend · codex` 或 `@backend-auto · hermes` |
| Task drawer | 显示完整 route | 可见 `lane`、`profile`、`worker`、`adapter`、`source`、`spawnable`、`reason` |
| Run history | 显示 worker 运行字段 | 可见 `profile`、`worker`、`adapter`、`external_run_id` |
| Orchestration panel | `Lane routing` 位于 `Profile routing & workers` 前面 | 可新增/编辑 `Lane key`、`Business profile`、`Worker adapter`、`Spawn mode`、`Workspace`、`Notes`；`Worker adapter` 下拉只来自 Worker adapters catalog |
| Orchestration panel | `Worker adapters` 是可保存配置表 | 去掉 `Where it is used` / `Availability` 展示列；保留 `Mode`；可保存 `enabled`、`command`、`argv_template`、`context_window`、`reasoning_effort` 到 `kanban.worker_adapters` |

### Manual UI flow

1. 启动 dashboard，打开 Kanban dashboard 页面。
2. 打开 Orchestration / 设置面板，确认区块顺序为 `Lane routing` / `Profile routing & workers` / `Worker adapters`。
3. 创建或确认存在业务 profile，例如 `code-engineer`。
4. 在 `Lane routing` 新增一条 manual lane：
   - `Lane key`: `backend`
   - `Business profile`: `code-engineer`
   - `Worker adapter`: `codex`
   - `Spawn mode`: `manual`
   - `Notes`: 任意说明
5. 保存后刷新页面或重新打开设置面板，确认 `backend -> code-engineer + codex + manual` 仍存在。
6. 创建一个 assignee/lane 为 `backend` 的 Kanban task。
7. 回到 board，确认 task card 显示 `@backend · codex`。
8. 在 Worker filter 选择 `codex`，该 task 可见；选择 `hermes`，该 task 被过滤。
9. 打开 task drawer，确认 route 显示：
   - `lane=backend`
   - `profile=code-engineer`
   - `worker=codex`
   - `adapter=codex`
   - `source=lane_config`
   - `spawnable=false`
   - `reason=manual lane is not auto-spawned`
10. 执行 dry-run dispatch，确认 preview 显示该 task 的 route 决策；manual lane 不显示为 crash/error，不产生 worker 进程，不把 task claim 成 running。
11. 再新增一条 Hermes auto lane：
   - `Lane key`: `backend-auto`
   - `Business profile`: `code-engineer`
   - `Worker adapter`: `hermes`
   - `Spawn mode`: `auto`
12. 创建 assignee/lane 为 `backend-auto` 的 task。
13. 确认 task card 显示 `@backend-auto · hermes`；dry-run 显示 `spawnable=true`、`source=lane_config`。
14. 真实 dispatch 后，Run history 显示 `profile=code-engineer`、`worker=hermes`、`adapter=hermes`。
15. 在 `Worker adapters` 中启用一个非 Hermes 本地进程 adapter，例如 `codex`，填写：
   - `Enabled`: true
   - `Command`: `/bin/echo` 或本机真实 CLI 路径
   - `Argv template`: `["{command}", "{prompt}"]`
   - `Context`: 正整数，例如 `200000`
   - `Reasoning`: `high`
16. 保存后刷新设置面板，确认这些值仍存在；后端 `config.yaml` 写入 `kanban.worker_adapters.codex`。

### Failure cases

| 场景 | UI 期望 |
| --- | --- |
| lane 指向不存在 profile | 保存失败，并提示 profile 不存在 |
| worker adapter 不存在 | 保存失败，并提示 unknown worker adapter |
| `codex` 未启用 | route / preview 显示不可 spawn，reason 是 adapter disabled |
| `codex` 启用但没有命令或 `argv_template` | route / preview 显示命令或模板缺失 |
| `Worker adapters` 填写非法 `argv_template` | 保存前阻止，并提示必须是 JSON array |
| `Worker adapters` 填写非法 context | 保存前阻止，并提示 context 必须是正整数 |
| `manual` lane | 显示 not auto-spawned，不作为错误 |

### Evidence required

UI 验收通过至少需要留下 5 个用户可见证据：

1. Board toolbar 出现 `Worker` filter。
2. `Lane routing` 可以保存 `backend -> code-engineer + codex + manual`。
3. Task card 显示 `@backend · codex`。
4. Task drawer 显示完整 route 和 manual reason。
5. dry-run dispatch 展示 route preview。
6. `Worker adapters` 可保存 adapter 配置；表格不再出现 `Where it is used` / `Availability` 两列。

## Chrome UI Acceptance Run

当前 UI 验收以最新产品边界为准：Worker adapters 只保留 `hermes`、`codex`、`claude-code`、`pi`；`manual` 是 Lane routing 的 `spawn_mode`，不是独立 adapter。此前包含 `human` / `remote-service` 的历史验收记录已废弃。

时间：2026-07-09 12:52:40 北京时间。

环境：

- 隔离 `HERMES_HOME=/tmp/hermes-kanban-ui-verify-no-human`
- dashboard: `http://127.0.0.1:9137/kanban`
- 业务 profile: `code-engineer`
- 验收 task: `t_2c43b6aa` / `Verify manual route from UI`

验收结果：

| 验收项 | 结果 | Chrome 可见证据 |
| --- | --- | --- |
| Board toolbar 出现 `Worker` filter | 通过 | toolbar 显示 `WORKER` / `All workers`，下拉验证了 `codex` 与 `hermes` 过滤。 |
| `Lane routing` 和 `Worker adapters` 可见 | 通过 | Orchestration settings 显示 `LANE ROUTING`、`PROFILE ROUTING & WORKERS`、`WORKER ADAPTERS`，且顺序一致。 |
| `Worker adapters` 字段语义可见 | 通过 | 表格显示 `ADAPTER`、`MODE`、`ENABLED`、`COMMAND`、`ARGV TEMPLATE`、`MODEL TUNING`；页面说明包含 Adapter 展示方式、Mode 只读、context window / reasoning effort 如何进入 argv/env。 |
| 删除无效 adapter | 通过 | Worker adapters 表格只显示 `claude-code`、`codex`、`hermes`、`pi`；页面不出现 `Human / terminal`、`remote-service`。 |
| 保存 adapter 配置 | 通过 | 点击 `Save worker adapters` 后页面显示 `Worker adapter settings saved.`。 |
| 保存 manual lane | 通过 | UI 保存 `backend -> code-engineer + codex + manual` 后显示 `Lane routing saved.`，lane 列表显示 `manual · manual lane is not auto-spawned`。 |
| Task card worker badge | 通过 | Ready 列 task `Verify manual route from UI` 显示 `@backend · codex` 和 `manual: codex`。 |
| Worker filter 生效 | 通过 | 选择 `codex` 时该 task 可见；选择 `hermes` 时 Ready 列显示 `— no tasks —`。 |
| Task drawer route 明细 | 通过 | Drawer 显示 `lane=backend · profile=code-engineer · worker=codex · adapter=codex · source=lane_config · not spawnable: manual lane is not auto-spawned`。 |
| dry-run dispatch route preview | 通过 | 点击 `Preview dispatch` 后显示 `t_2c43b6aa · ready · profile=code-engineer · worker=codex · adapter=codex · source=lane_config · not spawnable: manual lane is not auto-spawned` 和 `Skipped non-spawnable: t_2c43b6aa`。 |

验收中发现并修正：

- Profile routing 区旧文案仍写着 `worker adapter registry lands`，会误导用户以为 registry 还没落地。已改为 `Worker policy is a fallback; explicit Lane routing below controls dispatch.`
- 初始实现没有 dashboard dry-run preview UI，只能从 API 看到 `routes`。已补 `Preview dispatch` 按钮和 `Dispatch preview` 结果区，满足“用户能看到 route preview”的验收标准。

## UI Refinement Feedback

时间：2026-07-09 北京时间。

基于用户对 Kanban Orchestration settings 的验收反馈，新增以下界面边界：

| 区块 | 调整 |
| --- | --- |
| `Profile routing & workers` | `description` 改为只读，不再在 Kanban 中编辑或自动生成；description 属于多AGENT配置 / profile 设置。 |
| `Profile routing & workers` | 删除 `role_type`。代码审查确认它不参与 dispatcher route 解析，只是 UI/API/decompose metadata；当前页面和逻辑只保留 `primary_worker`。 |
| `Profile routing & workers` | `preferred_external_workers`、`external_worker_usage` 不是 Hermes 官方字段，而是本轮曾设计的项目内元数据；它们不直接影响 dispatcher，不应出现在 `Profile routing & workers` 中。 |
| `Profile routing & workers` | `primary_worker` 选项来自 worker adapter catalog；外部 worker 真正执行入口应走 `Lane routing`。 |
| `Profile routing & workers` | 删除每行重复说明小字，保留表头和控件；profile description 截断展示，鼠标悬浮可看全文。 |
| `Profile routing & workers` | 页面从表格、保存 payload、assignee/reassign 提示中移除 `preferred_external_workers` 和 `external_worker_usage`；后端仍保留旧字段兼容读取，避免破坏已有 profile.yaml。 |
| `Lane routing` | 增加“何时使用、如何维护”的 UI 说明；列表改为表格化展示 `lane / profile / worker / source / dispatch status / action`；fallback 行只能 override，显式 lane 行可 edit/remove。 |
| `Lane routing` | 增加 `workspace_kind / workspace_path` 默认值维护。通过 dashboard 创建任务且请求未显式设置 workspace 时，按 assignee 对应 lane 默认写入 task；已有任务不被回写覆盖。 |
| Orchestration settings | 区块顺序调整为 `Lane routing` / `Profile routing & workers` / `Worker adapters`，先看真实调度，再看 profile fallback，最后看 adapter 配置。 |
| `Lane routing` | `Worker adapter` 下拉只能来自 Worker adapters catalog，不再使用前端写死 fallback 列表；`spawn_mode` 选项按所选 adapter 的 `spawn_modes` 收敛。 |
| `Worker adapters` | 从只读目录改为配置表；去掉 `Where it is used` / `Availability` 两列，保留 `Mode`，增加可保存的 `enabled`、`command`、`argv_template`、`context_window`、`reasoning_effort`。 |
| `Worker adapters` | `context_window` / `reasoning_effort` 不是说明字段；它们会进入 adapter `argv_template` 占位符和 `HERMES_KANBAN_CONTEXT_WINDOW` / `HERMES_KANBAN_REASONING_EFFORT` 环境变量。 |
| `Worker adapters` | 删除 `human` 和 `remote-service`。当前没有官方要求必须内置这两个 adapter；`manual` 是 Lane routing 的 `spawn_mode`，远程服务类 worker 必须等有真实插件/服务集成后再注册。 |
| `Worker adapters` | `Adapter` 列显示为 `id · display_name`，第二行显示 `kind`。`id` 是 `kanban.lanes.<lane>.worker`、运行记录和 config 引用的稳定值；`display_name` 只给用户识别；`kind` 说明 dispatcher 如何接入，当前只保留 `local_process`。 |
| `Worker adapters` | `Mode` 来自 adapter catalog，只读。它约束 Lane routing 的 `spawn_mode`，不是用户配置项；可编辑项只保留 `enabled`、`command`、`argv_template`、`context_window`、`reasoning_effort`。 |

同步文档：`docs/wangliang/kanban页面说明.md`。
