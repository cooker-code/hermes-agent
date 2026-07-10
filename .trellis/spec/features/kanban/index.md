# Kanban

Kanban 把 task DAG、profile/agent adapter 路由和 worker run 组合成可观察的本地编排系统。用户可从 Dashboard、CLI、slash command 或 Agent tools 操作；SQLite 是状态真相。

```mermaid
flowchart LR
    UI["Dashboard Kanban"] --> API["Plugin FastAPI"]
    CLI["hermes kanban / slash"] --> DB["kanban_db"]
    Tools["kanban tools"] --> DB
    API --> DB
    Watcher["Gateway watchers / daemon"] --> Dispatch["dispatch_once"] --> Route["kanban_workers"]
    Route --> Worker["worker subprocess / agent adapter"]
    Worker --> DB
    DB --> SQLite["kanban.db"]
    DB --> Events["task events"] --> UI
```

## 阅读顺序

1. [Dashboard 前端](./frontend.md)
2. [后端、状态与 worker](./backend.md)
3. [任务与派发时序](./flows.md)

## 边界

- Kanban 拥有 board/task/link/run/comment/event/claim 和 worker route。
- Agent Core 执行 worker prompt，但不拥有 board 状态机。
- 默认 board 跨 profile 共享是 intentional design；不要按 profile 偷拆 DB。
- Dashboard localStorage 只保存所选 board，不是 task 状态真相。

## 技术栈与验证

- 前端：宿主 React Plugin SDK、plain JavaScript IIFE、REST、WebSocket、HTML5 DnD/Pointer。
- 后端：Python、FastAPI/Pydantic、SQLite WAL/CAS、subprocess、asyncio。
- `tests/plugins/test_kanban_dashboard_plugin.py`
- `tests/hermes_cli/test_kanban_core_functionality.py`
- `tests/hermes_cli/test_kanban_worker_routes.py`
- `tests/hermes_cli/test_kanban_dispatch_lock.py`

