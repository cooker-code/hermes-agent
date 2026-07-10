# TUI 后端与传输

## RPC 服务

`tui_gateway/server.py::handle_request()` 处理 `session.create/resume/interrupt`、`prompt.submit`、补全、审批响应和命令。`_run_prompt_submit()` 在后台执行 turn 并发送 `message.delta/complete`、`tool.*` 等事件。

```mermaid
classDiagram
    class Transport {
      +send(message)
      +close()
    }
    class StdioTransport
    class WSTransport
    class TeeTransport
    class GatewayServer {
      +handle_request(frame)
      -_run_prompt_submit(params)
    }
    Transport <|-- StdioTransport
    Transport <|-- WSTransport
    Transport <|-- TeeTransport
    GatewayServer --> Transport : "context-bound response path"
```

## 三种运行关系

| 模式 | 主通道 | 用途 |
|---|---|---|
| Standalone | newline JSON-RPC over stdio | `GatewayClient` spawn `python -m tui_gateway.entry` |
| Attach | JSON-RPC WebSocket `/api/ws` | 复用已运行 dashboard/serve gateway |
| Dashboard sidecar | stdio 仍是主通道；额外 `TeeTransport` 发布事件 | `/chat` sidebar 镜像 tool/session 事件 |

Sidecar 不是 TUI 的 backend，也不承载 response；详见 [共享传输](../../engineering/shared-transports.md)。

## 状态与错误

- Python session map 是当前进程运行态，SessionDB 是持久化真相。
- `_run_prompt_submit()` 必须保持 request ACK 与最终 event 分离。
- socket/stdio response 通过 contextvar 绑定原 transport，避免 attach 与 sidecar 串线。
- WebSocket 实际写错误应关闭；慢 event loop 的写超时不能误判为协议损坏。
- Interrupt 要关闭未完成 tool 序列，让下一 user message 保持 role alternation。

