# Web Dashboard 后端与通道

`hermes_cli/main.py::cmd_dashboard()` 准备 SPA、plugins/MCP 等运行上下文，再由 `hermes_cli/web_server.py` 启动 FastAPI。`hermes serve` 复用同一服务能力但可以 headless 跳过 SPA。

## 三条实时通道

| Endpoint | Owner | 作用 |
|---|---|---|
| `/api/pty` | `hermes_cli/pty_bridge.py::PtyBridge` | xterm 与真实 `hermes --tui` 的 raw terminal bytes |
| `/api/ws` | `tui_gateway/ws.py::handle_ws()` | Desktop/Web/TUI attach 的 JSON-RPC |
| `/api/pub`、`/api/events` | FastAPI channel fanout | PTY child sidecar 事件到 React sidebar |

```mermaid
flowchart LR
    Dashboard["cmd_dashboard()"] --> Server["start_server()"]
    Server --> REST["REST routes"]
    Server --> PTY["PtyBridge registry"]
    Server --> WS["tui_gateway.ws"]
    Server --> Fanout["pub/events fanout"]
    REST --> Config["config/plugins/MCP/state"]
    PTY --> Child["hermes --tui child"]
    WS --> Agent["AIAgent/session"]
```

## 认证与安全

- Loopback/insecure 使用 query token；browser gated socket 先通过 REST mint 30 秒单次 ticket。
- 服务端 spawn 的 PTY child 使用进程生命周期 internal token，避免慢启动或 reconnect 时单次 ticket 过期。
- host、origin、peer 与 plugin runtime gate 都是服务端边界，前端隐藏按钮不能代替授权。

## 状态与 fallback

- Python config、SessionDB、plugin registry 和 PTY registry 是运行真相。
- SPA dist 缺失和 headless serve 是不同情况；`serve` 成功不要求前端资产存在。
- PTY keepalive 只保留 terminal child，不等价于持久化 session。
- `/api/pub` 失败不得中断 PTY 主画面；sidebar 可显示降级状态。
- Dashboard build 通过不证明 WebSocket/PTY auth 正确，需运行 Python 集成测试。

