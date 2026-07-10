# Kanban 后端、状态与 Worker

## 主要模块

| 模块 | 职责 |
|---|---|
| `plugins/kanban/dashboard/plugin_api.py` | board/task/profile/adapter/orchestration/run/diagnostic REST + events |
| `hermes_cli/kanban_db.py` | domain、SQLite、DAG、claim、dispatcher、workspace/spawn |
| `hermes_cli/kanban_workers.py` | `AgentAdapterSpec`、availability、`WorkerRoute` |
| `hermes_cli/kanban.py` | CLI、daemon/watch/stats/diagnostics/specify/decompose |
| `gateway/kanban_watchers.py` | dispatcher、auto-decompose、notification watcher |

## 数据关系

```mermaid
classDiagram
    class Task
    class Run
    class Event
    class Comment
    class Attachment
    class AgentAdapterSpec
    class WorkerAvailability
    class WorkerRoute
    Task "1" --> "*" Run
    Task "1" --> "*" Event
    Task "1" --> "*" Comment
    Task "1" --> "*" Attachment
    Task "*" --> "*" Task : "task_links DAG"
    WorkerRoute *-- WorkerAvailability
    WorkerRoute --> AgentAdapterSpec
```

## Board 与存储

- default：共享 Hermes root `<root>/kanban.db`。
- named board：`<root>/kanban/boards/<slug>/kanban.db`，同目录拥有 workspaces/logs/attachments。
- CLI current board：`<root>/kanban/current`。
- 解析优先级：显式 `board=` > `HERMES_KANBAN_BOARD` > current 文件 > default。
- `HERMES_KANBAN_DB` 是 legacy 直接路径 override。

SQLite 使用 WAL、`BEGIN IMMEDIATE`、bounded busy retry、claim/status CAS。初始化先校验 header/健康度；损坏会备份并抛 `KanbanDbCorruptError`。

## 配置与兼容

`config.yaml:kanban` 拥有 dispatcher、tick interval、failure_limit、并发上限、auto_decompose、默认 orchestrator/assignee 和 `agent_adapters`。`worker_adapters`、`primary_worker` 等仅兼容 fallback；文档/API 输出应使用 canonical 名称。

Built-in adapters 包括 `hermes`、`codex`、`claude-code`、`pi`。非 Hermes 本地进程没有 `argv_template` 时，即使 binary 存在也不可 spawn。

## 失败和恢复

- board-scoped dispatch lock 已持有时，本 tick 直接 skip，不做写入。
- route/profile/adapter/binary/template 不可用时返回 `spawnable=false + reason`，dry-run 可见。
- spawn/crash/workspace failure 达到 `failure_limit` 自动 block/gave_up。
- rate-limit exit 75 进入 cooldown/requeue，不计永久失败。
- block kind 区分 dependency/needs_input/capability/transient；重复 unblock/block 可升级 triage。

