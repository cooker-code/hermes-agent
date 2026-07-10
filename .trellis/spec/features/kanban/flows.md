# Kanban 关键时序

## Task 状态

```mermaid
stateDiagram-v2
    [*] --> triage
    triage --> todo: 信息足够
    todo --> ready: dependencies complete
    ready --> running: claim
    running --> review: worker 完成待复核
    review --> done: 接受
    done --> archived: 归档
    running --> blocked: dependency/input/capability/transient
    blocked --> todo: 条件解除
    todo --> scheduled: 计划时间未到
    scheduled --> ready: 到期且依赖完成
    done --> todo: reopen 并重算下游
```

## 用户视角：Dashboard 更新

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant UI as KanbanPage
    participant API as plugin_api
    participant DB as kanban_db
    participant WS as stream_events

    User->>UI: 拖拽或编辑 task
    UI->>API: PATCH /tasks/{id}?board=...
    API->>DB: update/complete/block task
    DB->>DB: write_txn + append task_event
    alt 成功
        DB-->>UI: normalized task
        DB-->>WS: cursor event
        WS-->>UI: event
        UI->>UI: 250ms 合并 reload
        UI-->>User: 展示 canonical 状态
    else 冲突或校验失败
        API-->>UI: safe error
        UI-->>User: 回滚视图并提示原因
    end
```

## 方法视角：Worker 派发

```mermaid
sequenceDiagram
    autonumber
    participant Tick as Gateway watcher / daemon
    participant Dispatch as dispatch_once()
    participant DB as kanban_db
    participant Route as resolve_worker_route()
    participant Spawn as _default_spawn() / _spawn_agent_adapter()
    participant Worker as worker process

    Tick->>Dispatch: dispatch_once(board)
    Dispatch->>Dispatch: acquire board tick lock
    Dispatch->>DB: recompute_ready + release_stale_claims
    Dispatch->>Route: resolve profile/adapter policy
    alt 不可 spawn
        Route-->>Dispatch: spawnable=false + reason
        Dispatch-->>Tick: diagnostic/dry-run result
    else 可 spawn
        Dispatch->>DB: claim_task() CAS
        Dispatch->>DB: resolve_workspace()
        Dispatch->>Spawn: spawn(context + locked board env)
        Spawn-->>Worker: process starts
        loop worker 活跃
            Worker->>DB: heartbeat_claim()
        end
        alt 完成
            Worker->>DB: complete_task() + close Run + Event
        else 阻塞/失败
            Worker->>DB: block/requeue/gave_up + close Run
        end
    end
```

