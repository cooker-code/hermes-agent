# Web Dashboard

Web Dashboard 是 React/Vite 管理界面与 Python FastAPI 服务。设置、插件和管理页走 REST；`/chat` 通过 xterm.js 嵌入真实 `hermes --tui` PTY，不是另一套 React chat。

```mermaid
flowchart LR
    Browser["Browser React"] -->|"REST"| API["web_server FastAPI"]
    Browser -->|"raw PTY WebSocket"| PTY["/api/pty"]
    Browser -->|"JSON-RPC WebSocket"| RPC["/api/ws"]
    Browser -->|"event subscription"| Events["/api/events"]
    PTY --> Bridge["PtyBridge"] --> TUI["hermes --tui"]
    TUI -->|"stdio JSON-RPC"| TG["tui_gateway"]
    TUI -->|"sidecar publish"| Pub["/api/pub"] --> Events
    RPC --> TG
    TG --> Core["AIAgent"]
```

## 阅读顺序

1. [前端](./frontend.md)
2. [后端与通道](./backend.md)
3. [关键时序](./flows.md)

## 边界

- React 拥有页面、路由、管理交互和 xterm terminal 容器。
- Python 拥有 REST 数据、auth、PTY child、JSON-RPC gateway 和 canonical 状态。
- Plugin UI 通过 SDK/registry 接入，不直接绕过 plugin API。
- Desktop chat 独立；不要把 Desktop 的 JSON-RPC React chat 画成 Dashboard PTY。

## 技术栈与验证

- Vite、React 19、TypeScript、xterm.js、`@hermes/shared`、Vitest、ESLint。
- FastAPI/Uvicorn、PTY、WebSocket、OAuth/loopback auth。
- `npm run --prefix web typecheck`
- `npm test --prefix web`
- `python -m pytest tests/hermes_cli/test_web_server*.py -q`

