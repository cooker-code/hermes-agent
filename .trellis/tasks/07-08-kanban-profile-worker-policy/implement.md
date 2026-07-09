# Implementation plan: Kanban profile worker policy metadata

## Preconditions

- 当前任务仍处于 `planning`。
- 该任务是复杂任务，开始代码实现前需要人工确认本 `prd.md`、`design.md`、`implement.md`。
- 确认后执行 `python3 ./.trellis/scripts/task.py start 07-08-kanban-profile-worker-policy`，再进入代码修改。
- 当前会话的 Trellis active task 指向 `07-08-kanban-worker-adapter-registry`；实现前必须切到本任务，避免把前置任务的代码和后续 adapter registry 混在一起。

## Ordered steps

1. Profile metadata normalization
   - 在 `hermes_cli/profiles.py` 增加 worker policy 默认值和标准化 helper。
   - 扩展 `ProfileInfo`，新增 `role_type` 和 `worker_policy`。
   - 修改 `read_profile_meta()` 返回 description、description_auto、role_type、worker_policy 的完整结构。
   - 修改 `write_profile_meta()` 支持 `role_type`、`worker_policy` 可选写入，并保留未提交字段。

2. Profile metadata tests
   - 更新 `tests/hermes_cli/test_profile_describer.py` 里缺失/损坏 YAML 的断言。
   - 增加 role_type / worker_policy round-trip 测试。
   - 增加 description-only / policy-only preserve 测试。
   - 更新或补充 `tests/hermes_cli/test_profiles.py` 覆盖 `ProfileInfo` 字段。

3. Dashboard profile API
   - 在 `plugins/kanban/dashboard/plugin_api.py` 的 `DescribeBody` 增加 `role_type` 和 `worker_policy`。
   - `list_profile_roster()` 返回 `role_type` 和 `worker_policy`。
   - `update_profile_description()` 更名不强制要求，但内部要支持 description / role_type / worker_policy 一起 PATCH。
   - PATCH description-only 时继续把 `description_auto` 置为 `false`；policy-only 时不要改 `description_auto`。

4. Board policy lookup
   - 在 plugin API 添加一个小 helper，从 `list_profiles()` 生成 `profile_policies` lookup。
   - `get_board()` 顶层返回 `profile_policies`。
   - 不改 `assignees` SQL 和现有字段 shape。

5. Dashboard API tests
   - 更新 `tests/plugins/test_kanban_dashboard_plugin.py`：
     - empty board 断言新增 `profile_policies` 类型。
     - `/profiles` 返回 metadata。
     - PATCH description / PATCH policy 分别不丢另一侧字段。
     - board task assignee 能匹配到 profile policy lookup。

6. Decomposer roster
   - 修改 `hermes_cli/kanban_decompose.py` 的 `_build_roster()`，把 `role_type` 和 `worker_policy` 加入 entry。
   - 修改 `_format_roster()`，只追加简洁 worker hint，不改输出 schema。
   - 更新 `tests/hermes_cli/test_kanban_decompose.py`，使用 fake profile 对象带新字段并断言 prompt 文本包含 worker hint。

7. Dashboard bundle UI
   - 在 `plugins/kanban/dashboard/dist/index.js` 增加 worker policy 常量和逗号数组解析/格式化 helper。
   - 将 `Profile descriptions` 区域升级为 `Profile routing & workers`。
   - 扩展 `ProfileDescriptionRow`：
     - description draft
     - role type draft
     - primary worker draft
     - preferred workers draft
     - external usage draft
   - 保存时一次 PATCH description + policy。
   - `primary_worker !== "hermes"` 时显示 metadata-only 提示。
   - `TaskCard` 增加只读 worker badge。
   - `AssigneeEditor` 非编辑态增加 policy hint。
   - 诊断恢复区的 `Reassign to` 仍按 profile 分配，但选项需要合并当前 board assignees 与 `profile_policies` 中的已安装 profile，并在选中项旁显示 primary worker / preferred workers，避免用户看不出 profile 与 worker policy 的串联关系。
   - 不新增 worker filter，不改现有 assignee filter。

8. Bundle/string regression tests
   - 在现有 dashboard plugin 测试或合适的 bundle 测试中断言以下字符串存在：
     - `Profile routing & workers`
     - `Metadata only: dispatcher still starts Hermes profiles until worker adapter registry lands.`
     - `Primary worker`
     - `Preferred external workers`
     - `Selected profile routes to primary worker`

9. Dispatcher non-regression
   - 不修改 `hermes_cli/kanban_db.py#dispatch_once`、`_default_spawn()` 或 profile spawn 判定。
   - 跑现有 dispatcher dry-run / spawn 相关定向测试，确认行为保持。

## Validation commands

优先运行：

```bash
python3 -m pytest tests/hermes_cli/test_profile_describer.py tests/hermes_cli/test_profiles.py -q
python3 -m pytest tests/plugins/test_kanban_dashboard_plugin.py -q
python3 -m pytest tests/hermes_cli/test_kanban_decompose.py -q
python3 -m pytest tests/hermes_cli/test_kanban_db.py -q -k "dispatch_dry_run or dispatch_promotes_ready_and_spawns or dispatch_review_dry_run"
```

如果 pytest 环境不完整，至少运行：

```bash
python3 -m py_compile hermes_cli/profiles.py hermes_cli/kanban_decompose.py plugins/kanban/dashboard/plugin_api.py
```

UI 自测可选：

- 启动 dashboard 或已有开发服务。
- 打开 Kanban board。
- 展开 `Orchestration settings`。
- 验证 profile 行可以保存 description / role type / worker policy。
- 把 primary worker 改成 `codex`，确认只显示 metadata-only 提示，不暗示已经会自动启动 Codex。
- 创建或打开带 assignee 的任务，确认卡片和抽屉只读显示 worker hint。
- 打开带诊断恢复 action 的任务，确认 `Reassign to` 下拉的 profile 选项带 `worker: ...` 标签，并在选中 profile 后显示 primary worker / preferred workers 摘要。

## Review gates

- Gate 1: 文档确认后才能 `task.py start`。
- Gate 2: backend metadata 测试通过后再改 dashboard bundle。
- Gate 3: `/board` 和 `/profiles` API 测试通过后再做 UI 自测。
- Gate 4: dispatcher 定向测试通过后才能声明“未改变调度语义”。

## Explicit non-goals

- 不实现 `kanban.lanes`。
- 不实现 `worker-adapters` API。
- 不新增 board worker filter。
- 不迁移 `task_runs`。
- 不让 Codex / Claude Code / Pi 自动 claim 或 complete Kanban task。
