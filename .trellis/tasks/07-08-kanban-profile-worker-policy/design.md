# Design: Kanban profile worker policy metadata

## Scope

本任务只把 profile 的 worker 偏好变成可读、可写、可展示的 metadata。它不改变 Kanban dispatcher 的真实启动路径，不引入 worker adapter registry，也不把 `tasks.assignee` 改成 worker 字段。

核心边界：

- `profile.yaml` 是 profile 自身 metadata 的来源，继续独立于用户行为配置 `config.yaml`。
- `tasks.assignee` 仍是当前任务的一手路由字段。
- `kanban.worker_profiles` 仍表示 dashboard 可选 profile 名单，不表示外部 worker registry。
- dispatcher 仍只按现有逻辑启动已安装 Hermes profile，即 `hermes -p <assignee> chat -q ...`。

## Data Model

`profile.yaml` 新增两个可选字段：

```yaml
description: "业务角色说明"
description_auto: false
role_type: business-profile
worker_policy:
  primary_worker: hermes
  preferred_external_workers:
    - codex
    - claude-code
  external_worker_usage: "适合需要可见 Codex 线程或人工验收的任务"
```

标准化输出字段：

```python
{
    "description": str,
    "description_auto": bool,
    "role_type": "business-profile" | "legacy-tool-lane" | str,
    "worker_policy": {
        "primary_worker": str,
        "preferred_external_workers": list[str],
        "external_worker_usage": str,
    },
}
```

默认值：

- `role_type`: `business-profile`
- `worker_policy.primary_worker`: `hermes`
- `worker_policy.preferred_external_workers`: `[]`
- `worker_policy.external_worker_usage`: `""`

未知 `role_type` / worker 字符串不在 metadata 层报错。这个任务只负责保留和展示；真实 worker 可用性、adapter 校验和回退语义留给 `07-08-kanban-worker-adapter-registry`。

## Backend Contracts

### Profile metadata owner

落点：`hermes_cli/profiles.py`

- 新增集中标准化 helper，避免 API、decomposer、测试分别解析 `profile.yaml`。
- `read_profile_meta()` 继续吞掉缺失、损坏、非 dict YAML，并返回完整默认结构。
- `write_profile_meta()` 支持可选参数 `role_type` 和 `worker_policy`。
- `write_profile_meta()` 必须先读已有 YAML，再只覆盖显式提交的字段；description-only 写入不能删除 policy，policy-only 写入不能删除 description。
- `ProfileInfo` 新增 `role_type: str` 和 `worker_policy: dict` 字段，`list_profiles()` 从 `read_profile_meta()` 填充。

### Dashboard profile API

落点：`plugins/kanban/dashboard/plugin_api.py`

`GET /api/plugins/kanban/profiles` 每个 profile 增加：

```json
{
  "role_type": "business-profile",
  "worker_policy": {
    "primary_worker": "hermes",
    "preferred_external_workers": [],
    "external_worker_usage": ""
  }
}
```

`PATCH /api/plugins/kanban/profiles/{profile_name}` 支持：

```json
{
  "description": "业务角色说明",
  "role_type": "business-profile",
  "worker_policy": {
    "primary_worker": "codex",
    "preferred_external_workers": ["codex", "claude-code"],
    "external_worker_usage": "需要可见线程时优先"
  }
}
```

兼容要求：

- 只提交 `description` 时行为与现有接口一致，并把 `description_auto` 置为 `false`。
- 只提交 policy 时保留 description / description_auto。
- profile 不存在仍返回 404。
- 损坏 profile.yaml 不导致 `/profiles` 500。

### Board payload

落点：`plugins/kanban/dashboard/plugin_api.py#get_board`

保留：

```json
"assignees": ["code-engineer"]
```

新增顶层 lookup，命名采用 `profile_policies`，避免与后续真实 worker adapter list 的 `workers` 混淆：

```json
"profile_policies": {
  "code-engineer": {
    "role_type": "business-profile",
    "worker_policy": {
      "primary_worker": "hermes",
      "preferred_external_workers": ["codex"],
      "external_worker_usage": "..."
    }
  }
}
```

该 lookup 只包含已安装 profiles。历史任务里已不存在的 assignee 不报错，前端按缺失处理。

### Decomposer roster

落点：`hermes_cli/kanban_decompose.py`

`_build_roster()` 在每个 roster entry 增加 `role_type` 和 `worker_policy`。`_format_roster()` 在描述后追加简短 worker hint，例如：

```text
- code-engineer: 代码实现。 role=business-profile; primary_worker=hermes; preferred_external_workers=codex
```

约束：

- 不改 LLM 输出 schema。
- 不要求 decomposer 输出 worker。
- invalid assignee fallback 仍只基于 profile name。

## Frontend Contracts

落点：`plugins/kanban/dashboard/dist/index.js`

这是当前仓库的 dashboard bundle 源文件，任务直接修改该文件并用字符串/接口测试兜底。

### Settings panel

`OrchestrationPanel` 中将 `Profile descriptions` 改为 `Profile routing & workers`。

`ProfileDescriptionRow` 升级为 profile routing row：

- description 输入保持原有功能。
- `Role type` 使用 select，值为 `business-profile` / `legacy-tool-lane`。
- `Primary worker` 使用 select，值为 `hermes`、`codex`、`claude-code`、`pi`、`human`、`remote`。
- `Preferred external workers` 使用逗号分隔输入，保存为字符串数组。
- `External worker usage` 使用短文本输入。
- 保存请求复用 `/profiles/{profile_name}` PATCH，把 description、role_type、worker_policy 一起提交。

当 `primary_worker !== "hermes"` 时显示固定提示：

```text
Metadata only: dispatcher still starts Hermes profiles until worker adapter registry lands.
```

### Board and drawer hints

前端新增一个只读 helper：

```js
function profilePolicyForAssignee(boardData, assignee) { ... }
```

使用位置：

- `TaskCard`: `@assignee` 旁显示 `worker: hermes` 样式的小徽标，缺失 lookup 时不显示。
- `AssigneeEditor` 非编辑态：在 assignee 值旁或下方显示 `Primary worker` 和 `Preferred external workers`。

不新增 worker filter，不改变 `Assignee` filter、拖拽、批量重分配、drawer assignee 编辑。

## Compatibility

- 旧 `profile.yaml` 缺字段时返回完整默认值。
- 损坏 `profile.yaml` 的行为保持 fail-soft。
- 旧 dashboard 客户端忽略新增字段即可继续工作。
- 旧测试里只断言 `description` 的路径不应因为新增字段而失败。
- unknown worker 值保留为字符串；metadata 任务不负责判定它是否可执行。

## Testing Strategy

后续实现时至少覆盖：

- `tests/hermes_cli/test_profile_describer.py`
  - 缺失 metadata 返回新默认结构。
  - 读取完整 `role_type` / `worker_policy`。
  - 损坏 YAML fail-soft 并返回默认结构。
  - description-only 写入保留 policy。
  - policy-only 写入保留 description。
- `tests/hermes_cli/test_profiles.py`
  - `ProfileInfo` 暴露 `role_type` / `worker_policy`。
  - `list_profiles()` 对旧 profile、损坏 profile.yaml 不抛错。
- `tests/plugins/test_kanban_dashboard_plugin.py`
  - `/profiles` 返回 policy。
  - PATCH description 不丢 policy。
  - PATCH policy 不丢 description。
  - `/board` 保留 `assignees: string[]`，并新增 `profile_policies`。
- `tests/hermes_cli/test_kanban_decompose.py`
  - roster 中包含 role / worker hint。
  - fallback assignee 逻辑不变。
- bundle 字符串测试或现有 dashboard plugin 测试
  - 包含 `Profile routing & workers`。
  - 包含 metadata-only 提示。
  - 包含 `Primary worker` / `Preferred external workers`。

## Rollback

如果实现有问题，可以只回退新增 metadata 字段的读取展示，不需要迁移数据库。`profile.yaml` 多出的字段对旧代码应保持无害；旧代码会忽略它们。
