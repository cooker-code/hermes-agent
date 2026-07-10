# 共享传输契约

Hermes 有多条通信通道。它们复用部分 JSON-RPC 语义，但载荷、生命周期和认证方式不同，不能统称为“WebSocket”。

```mermaid
flowchart LR
    Desktop["Desktop Renderer"] -->|"JSON-RPC WebSocket"| WS["/api/ws"]
    WebClient["Web client"] -->|"JSON-RPC WebSocket"| WS
    TUI["Ink TUI"] -->|"newline JSON-RPC / stdio"| Stdio["tui_gateway.entry"]
    TUI -->|"attach: JSON-RPC WebSocket"| WS
    Terminal["Dashboard xterm"] -->|"raw PTY bytes"| PTY["/api/pty"]
    Sidecar["TUI sidecar publisher"] -->|"event mirror"| Pub["/api/pub"]
    Pub --> Events["/api/events"] --> Sidebar["Dashboard sidebar"]
    WS --> Server["tui_gateway.server"]
    Stdio --> Server
```

## 通道对照

| 通道 | 消费者 | 载荷 | 生命周期 | 认证 |
|---|---|---|---|---|
| `/api/ws` | Desktop、Web、attach TUI | JSON-RPC request/response/event | socket 断开即关闭；client 管 pending request | loopback token 或 30 秒单次 ticket |
| stdio | standalone TUI | 每行一个 JSON-RPC frame | Python 子进程随 TUI 生命周期 | 本地父子进程边界 |
| `/api/pty` | Dashboard `/chat` | 原始 PTY bytes；resize 是 `ESC[RESIZE:cols;rows]` | attach token 可让 child 跨 socket 断开存活 | browser ticket；child 使用 internal token |
| `/api/pub` → `/api/events` | TUI sidecar → Dashboard sidebar | tool/session 事件镜像 | best effort，不承载终端画面 | internal channel token + browser gate |
| REST | Desktop/Web 管理功能 | HTTP JSON | request scoped | loopback token 或 OAuth session |

## TypeScript 客户端关系

```mermaid
classDiagram
    class JsonRpcGatewayClient {
      +connect()
      +request(method, params, signal)
      +close()
      -pending
      -dispatchEvent()
    }
    class HermesGateway
    class WebGatewayClient
    class TuiGatewayClient {
      +spawnStdio()
      +attachWebSocket()
      +publishSidecar()
    }
    JsonRpcGatewayClient <|-- HermesGateway
    JsonRpcGatewayClient <|-- WebGatewayClient
    TuiGatewayClient ..> JsonRpcGatewayClient : "协议相似但不继承"
```

- `apps/shared/src/json-rpc-gateway.ts` 只拥有 browser/client 通用连接契约，不拥有 React、服务端或状态库。
- `apps/desktop/src/hermes.ts::HermesGateway` 和 Web client 复用 `JsonRpcGatewayClient`。
- `ui-tui/src/gatewayClient.ts` 需要 spawn、stdio、attach 和 sidecar，故为独立 client。
- Python `tui_gateway/transport.py` 用 `StdioTransport`、`WSTransport`、`TeeTransport` 把响应路由回正确 transport。

## JSON-RPC 请求与事件

```mermaid
sequenceDiagram
    autonumber
    participant Client as JsonRpcGatewayClient
    participant Socket as WebSocket /api/ws
    participant Handler as tui_gateway.ws.handle_ws()
    participant Server as server.handle_request()

    Client->>Socket: connect(token 或 ticket)
    Socket->>Handler: accept
    Handler-->>Client: gateway.ready event
    Client->>Handler: {id, method, params}
    Handler->>Server: handle_request(frame)
    Server-->>Client: {id, result}
    loop 长任务期间
        Server-->>Client: method-specific event
    end
    alt socket 错误或超时
        Client->>Client: reject all pending requests
        Client->>Client: 按 consumer 策略重连
    end
```

`prompt.submit` 的 response 只表示请求已接受；最终完成由 `message.complete` 等事件表达。调用方不得把 ACK 当最终回复。

## 修改规则

- 新增或修改 method/event 时，同时更新 producer、全部 consumer、类型定义、相关功能 Spec 和本页。
- 修改 `/api/pty` 不得只跑 JSON-RPC 测试；resize、detach/reconnect、child EOF 需单独验证。
- 修改 auth 时覆盖 token、single-use ticket、internal token 三种调用者。
- 不在 `apps/shared` 放 UI 状态或业务规则。

## 代表验证

- `tests/tui_gateway/`
- `tests/hermes_cli/test_web_server_auth.py`
- `tests/hermes_cli/test_web_server_pty*.py`
- `ui-tui/src/__tests__/gatewayClient.test.ts`
- `apps/desktop/src/hermes.test.ts`

