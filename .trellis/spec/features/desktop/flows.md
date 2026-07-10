# Desktop 关键时序

## 用户视角：启动与聊天

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant App as Desktop
    participant Backend as 本地 backend
    participant Agent as Agent Core

    User->>App: 打开 Desktop/profile
    App->>Backend: 启动或复用 profile backend
    Backend-->>App: ready + 连接信息
    User->>App: 输入并提交消息
    App->>Backend: prompt.submit
    Backend-->>App: accepted
    Backend->>Agent: 执行 turn
    loop 模型或工具产生增量
        Agent-->>App: message.delta / tool.* event
    end
    alt 成功
        Agent-->>App: message.complete
        App-->>User: 展示最终回复
    else 失败
        Agent-->>App: error event
        App-->>User: 展示错误与恢复入口
    end
```

## 方法视角：真实调用链

```mermaid
sequenceDiagram
    autonumber
    participant Submit as useSubmitPrompt()
    participant Gateway as HermesGateway.request()
    participant WS as /api/ws
    participant Handler as handle_ws()
    participant Server as handle_request()
    participant Agent as AIAgent.run_conversation()
    participant DB as SessionDB

    Submit->>Submit: create 或 resume session
    Submit->>Gateway: request("prompt.submit", params)
    Gateway->>WS: JSON-RPC frame
    WS->>Handler: receive frame
    Handler->>Server: handle_request(frame)
    Server-->>Gateway: request ACK
    Server->>Agent: run_conversation(message)
    Agent->>DB: load/persist session + messages
    loop delta/tool/progress
        Agent-->>Server: callback
        Server-->>Gateway: JSON-RPC event
        Gateway-->>Submit: dispatch event
    end
    Agent-->>Server: final result
    Server-->>Gateway: message.complete
```

ACK 与 `message.complete` 是两个阶段；断线恢复必须根据 session 状态判断，不能把所有未见 completion 的提交直接重放。

