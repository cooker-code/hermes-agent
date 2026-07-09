# Capture Kanban profile worker policy metadata

## Goal

第一步先把 Kanban 的 profile / worker 概念边界落到元数据层：Hermes 能读取并展示 `profile.yaml` 中的 `role_type` 与 `worker_policy`，让 decomposer、dashboard 和人工操作都能看到“业务 profile 的默认执行策略”。本任务不改变 dispatcher 行为，当前稳定的 Hermes profile lane 仍然按 `hermes -p <assignee>` 启动。

## Current Flow

当前 `tasks.assignee` 同时承担“业务角色”和“Hermes profile 启动目标”两层含义。

```mermaid
flowchart TD
  A["用户 / Dashboard / CLI 创建 Kanban 任务"] --> B["tasks.assignee = code-engineer / data-engineer"]
  B --> C["gateway / CLI dispatcher 调用 dispatch_once"]
  C --> D{"assignee 是否是已安装 Hermes profile?"}
  D -- "是" --> E["claim_task: ready -> running"]
  E --> F["resolve workspace / worktree"]
  F --> G["_default_spawn"]
  G --> H["启动 hermes -p <assignee> chat -q 'work kanban task <id>'"]
  H --> I["Hermes worker 读取 HERMES_KANBAN_TASK"]
  I --> J["kanban_show 读取任务上下文"]
  J --> K["执行任务"]
  K --> L{"完成还是阻塞?"}
  L -- "完成" --> M["kanban_complete"]
  L -- "阻塞" --> N["kanban_block"]
  M --> O["task_runs / task_events / tasks 状态回写"]
  N --> O
  D -- "否" --> P["skipped_nonspawnable"]
  P --> Q["不自动启动，等待人工 / 外部 lane 自己 claim_task"]
```

## Target Flow For This Task

本任务只补“可读、可展示、可被路由决策引用”的 profile policy 层，不引入新的 worker 启动方式。

```mermaid
flowchart TD
  A["profile.yaml"] --> B["description: 业务角色说明"]
  A --> C["role_type: business-profile / legacy-tool-lane"]
  A --> D["worker_policy"]
  D --> E["primary_worker: hermes"]
  D --> F["preferred_external_workers: codex / claude-code / pi"]
  D --> G["external_worker_usage: 使用边界说明"]

  B --> H["read_profile_meta / ProfileInfo"]
  C --> H
  D --> H
  H --> I["profile list / dashboard profiles"]
  H --> J["Kanban /board workers payload"]
  H --> K["decomposer 可看见业务角色与 worker 偏好"]

  K --> L["仍然输出业务 assignee，例如 code-engineer"]
  L --> M["当前 dispatcher 仍走 hermes -p <assignee>"]
```

## Requirements

- `profile.yaml.description` 继续只描述业务角色，不混入“maps to codex/hermes”这类执行器语义。
- `profile.yaml` 支持并保留 `role_type` 字段，至少覆盖 `business-profile` 和 `legacy-tool-lane`。
- `profile.yaml` 支持并保留 `worker_policy` 字段，至少覆盖 `primary_worker`、`preferred_external_workers`、`external_worker_usage`。
- `read_profile_meta()` 和 `ProfileInfo` 应暴露这些元数据；缺失或损坏字段不能破坏旧 profile。
- `write_profile_meta()` 更新 description 时不能误删已有 `role_type` / `worker_policy`。
- Dashboard profile API 和 Kanban board payload 应能展示这些字段，方便人工区分业务 profile 与兼容性工具 lane。
- Kanban decomposer 的 profile roster 可以读取这些字段作为路由提示，但本任务不要求改变 LLM 输出 schema。
- 本任务不得改变 `dispatch_once()`、`_default_spawn()` 和 `hermes -p <assignee>` 的默认调度语义。
- 现有 `kanban.worker_profiles` roster 继续表示“dashboard 可选 profile 名单”，不是 external worker registry。

## UI Scope

本任务的 UI 改动只发生在 Kanban dashboard plugin，不改桌面 Profile rail、TUI 或全局 profile 管理页。

### 1. Kanban 设置面板增加 worker policy 编辑区

位置：`plugins/kanban/dashboard/dist/index.js` 的 `OrchestrationPanel`。

当前展开面板里已有：

- `Orchestrator profile`
- `Default assignee`
- `Orchestration mode`
- `Profile descriptions`

本任务要把 `Profile descriptions` 区域升级为 `Profile routing & workers`。每个 profile 行仍保留 description 编辑，同时增加：

- `Role type`：下拉或分段控件，值为 `business-profile` / `legacy-tool-lane`。
- `Primary worker`：下拉控件，值先支持 `hermes`、`codex`、`claude-code`、`pi`、`human`、`remote`；默认值为 `hermes`。
- `Preferred external workers`：可用逗号输入或轻量 chips，保存为字符串数组。
- `External worker usage`：短文本输入，说明什么时候应优先使用外部 worker。

交互边界：

- 保存入口可以复用 profile description 行上的 `Save`，也可以拆成 `Save policy`，但必须把 description 和 worker policy 都通过 `/api/plugins/kanban/profiles/{profile_name}` 持久化到 `profile.yaml`。
- 当 `Primary worker != hermes` 时，UI 必须显示轻量提示：`Metadata only: dispatcher still starts Hermes profiles until worker adapter registry lands.` 目的是避免用户误以为本任务已经支持 Codex / Claude Code 自动执行。
- `Role type` / `Primary worker` 只改变 metadata，不改变当前 Kanban 任务创建、claim、spawn 行为。

### 2. Board 页面只展示 worker 提示，不新增 worker 过滤器

位置：

- `plugins/kanban/dashboard/dist/index.js` 的 `TaskCard`，当前只显示 `@assignee`。
- `plugins/kanban/dashboard/dist/index.js` 的 `AssigneeEditor` / drawer meta 区，当前只显示 `Assignee`。

本任务只在已有 assignee 展示旁边增加只读 worker hint：

- 卡片：当任务 assignee 能匹配到 profile policy 时，显示 `worker: hermes` 这类小徽标或 tooltip。
- 抽屉：`Assignee` 行下方或旁边显示 `Primary worker`、`Preferred external workers`。

不新增全局 `Worker` 筛选器，因为任务的一手路由字段仍是 `assignee`。worker 过滤器等到第二步 `worker adapter registry` 有真实 worker run 语义后再做。

### 3. API contract

- `GET /api/plugins/kanban/profiles`：每个 profile 返回 `role_type`、`worker_policy`。
- `PATCH /api/plugins/kanban/profiles/{profile_name}`：除 description 外，也能更新 `role_type` 和 `worker_policy`，并保留未提交字段。
- `GET /api/plugins/kanban/board`：保留现有 `assignees: string[]`，新增 `workers` 或 `profile_policies` 字段，用于前端按 assignee 查 worker hint。不能把 `assignees` 改成对象数组，避免破坏现有过滤器和测试。

## Acceptance Criteria

- [ ] 读取包含 `role_type` / `worker_policy` 的 `profile.yaml` 时，`read_profile_meta()` 返回结构化字段；缺失字段时默认 `role_type=business-profile`、`worker_policy.primary_worker=hermes`。
- [ ] `ProfileInfo` 包含 `role_type` 和 `worker_policy`，旧 profile、损坏 `profile.yaml`、未知 worker 字段都不影响 `list_profiles()` 成功返回。
- [ ] `write_profile_meta()` 和 dashboard PATCH 更新 description 时，原有 `role_type` / `worker_policy` 不丢失；PATCH 更新 policy 时也不丢失 description。
- [ ] `GET /api/plugins/kanban/profiles` 返回每个 profile 的 `role_type` 和 `worker_policy`，供设置面板渲染。
- [ ] `PATCH /api/plugins/kanban/profiles/{profile_name}` 支持保存 `role_type`、`worker_policy.primary_worker`、`worker_policy.preferred_external_workers`、`worker_policy.external_worker_usage`。
- [ ] `GET /api/plugins/kanban/board` 保持 `assignees: string[]` 兼容，同时新增 profile policy lookup（命名为 `workers` 或 `profile_policies`），卡片和抽屉可以基于 assignee 展示 worker hint。
- [ ] Kanban dashboard 的 `OrchestrationPanel` 展开后，`Profile descriptions` 升级为 `Profile routing & workers`，每个 profile 行能编辑 description、role type、primary worker、preferred external workers、external usage。
- [ ] 当 `primary_worker` 不是 `hermes` 时，Kanban dashboard 明确显示 metadata-only 提示，不暗示 dispatcher 已经会启动外部 worker。
- [ ] `TaskCard` 和任务抽屉能在 assignee 旁展示只读 worker hint；未匹配 profile 或缺失 policy 时不报错、不显示错误状态。
- [ ] Board toolbar 的 `Assignee` 筛选器仍按 profile/assignee 工作，不新增 worker filter，不改变现有拖拽、批量 reassign、drawer assignee 编辑行为。
- [ ] decomposer roster 能在不破坏现有 prompt 的前提下引用业务描述和 worker policy。
- [ ] dispatcher dry-run 行为与当前一致，仍只自动 spawn 已安装 Hermes profile。
- [ ] 新增或更新测试覆盖 profile metadata、dashboard `/profiles`、dashboard `/board` policy payload、dashboard bundle 中 worker policy UI 字符串，以及 Kanban decomposer roster。

## Notes

- 这是后续 worker adapter registry 的前置任务。完成后，系统知道“某个业务 profile 偏好哪些 worker”，但还不会直接把任务交给 Codex / Claude Code / Pi。
