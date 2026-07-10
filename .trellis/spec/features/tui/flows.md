# TUI 关键时序

## 用户视角

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant TUI as Ink TUI
    participant Gateway as Python Gateway
    participant Agent as Agent Core

    User->>TUI: 启动 hermes --tui
    TUI->>Gateway: spawn stdio 或 attach WebSocket
    Gateway-->>TUI: gateway.ready
    User->>TUI: 输入消息
    TUI->>Gateway: prompt.submit
    Gateway-->>TUI: accepted
    Gateway->>Agent: 执行 turn
    loop 处理期间
        Agent-->>TUI: 文本增量、工具活动、交互请求
    end
    alt 完成
        Agent-->>TUI: message.complete
        TUI-->>User: 渲染最终回复并恢复输入
    else 中断或失败
        Agent-->>TUI: interrupted/error
        TUI-->>User: 显示可恢复状态
    end
```

## 方法视角

```mermaid
sequenceDiagram
    autonumber
    participant Submit as submissionCore
    participant Client as GatewayClient.request()
    participant Transport as StdioTransport / WebSocket
    participant Server as server.handle_request()
    participant Worker as _run_prompt_submit()
    participant Agent as AIAgent.run_conversation()

    Submit->>Client: request("prompt.submit", params)
    Client->>Transport: write JSON-RPC frame
    Transport->>Server: handle_request(frame)
    Server-->>Client: ACK response
    Server->>Worker: create background task
    Worker->>Agent: run_conversation(message)
    loop callback events
        Agent-->>Worker: delta/tool/approval
        Worker-->>Transport: event frame
        Transport-->>Client: dispatch
        Client-->>Submit: update UI state
    end
    Agent-->>Worker: final result
    Worker-->>Client: message.complete
```

## Session 恢复状态

```mermaid
stateDiagram-v2
    [*] --> connecting
    connecting --> ready: gateway.ready
    ready --> running: prompt.submit
    running --> ready: complete/error/interrupted
    ready --> recovering: child/socket lost
    running --> recovering: child/socket lost
    recovering --> ready: restart + session.resume
    recovering --> failed: recovery budget exhausted
    failed --> connecting: 用户重试
```

