# Desktop 后端与状态

## 启动模式

`hermes_cli/main.py::cmd_dashboard()` 在 headless serve 下设置 `HERMES_SERVE_HEADLESS=1`，跳过 Dashboard SPA，但复用 `hermes_cli/web_server.py` 的 FastAPI、认证和 `/api/ws`。`tui_gateway/ws.py::handle_ws()` 把 frame 交给 `tui_gateway/server.py::handle_request()`。

```mermaid
flowchart LR
    Main["Electron Main"] -->|"spawn"| CLI["hermes serve"]
    CLI --> FastAPI["web_server FastAPI"]
    FastAPI --> WS["/api/ws"]
    WS --> TGS["tui_gateway.server"]
    TGS --> Agent["AIAgent"]
    TGS --> DB["SessionDB"]
```

## 状态所有权

- `SessionDB` 是 session、messages 和恢复信息的 canonical owner。
- Python backend 拥有 Agent、工具、审批、流事件和 profile 配置。
- Electron Main 拥有 backend process、窗口和本地系统集成。
- Renderer nanostores 只保存可丢弃的视图/连接状态。

## 错误与兼容

- `serve` 不可用时只为旧 runtime fallback 到 `dashboard --no-open`，不是新 canonical 命令。
- backend 端口由进程 ready 信息发现，不能写死。
- session-not-found 或 request timeout 时，prompt 提交路径允许恢复 session 后重试一次；不能无限重放可能已接受的请求。
- socket 重连会刷新 auth URL；profile socket 使用 bounded backoff。
- Headless serve 不提供 SPA，不能把 Dashboard 静态资源作为 Desktop backend 就绪条件。

## 安全边界

Browser-gated WebSocket 使用短期单次 ticket；loopback/insecure 模式使用 token。backend 仍需校验 host、origin 和 peer，不能因 Electron 是本地进程而跳过服务端门禁。

