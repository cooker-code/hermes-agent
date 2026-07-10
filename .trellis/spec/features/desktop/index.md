# Desktop

Desktop 是独立的 Electron + React 聊天运行面。Electron Main 为每个 profile 管理本地 Python backend，sandbox Preload 暴露受控 IPC；Renderer 通过共享 JSON-RPC client 连接 headless `hermes serve`。它不是 Dashboard `/chat` 的桌面壳。

```mermaid
flowchart LR
    User["用户"] --> Renderer["React Renderer"]
    Renderer --> Store["nanostores / TanStack Query"]
    Renderer --> Preload["sandbox Preload API"]
    Preload --> Main["Electron Main"]
    Main -->|"spawn per profile"| Serve["hermes serve --port 0"]
    Renderer -->|"JSON-RPC WebSocket"| Serve
    Serve --> TG["tui_gateway"] --> Core["AIAgent"]
    Serve --> State["SessionDB / config"]
```

## 阅读顺序

1. [前端与主进程](./frontend.md)
2. [Python 后端与状态](./backend.md)
3. [启动和聊天时序](./flows.md)
4. 跨模块协议见 [共享传输](../../engineering/shared-transports.md)

## 功能边界

- 拥有：Desktop 窗口、profile backend 进程、Renderer 会话/聊天体验、受控系统能力。
- 不拥有：Agent Core 业务规则、Python canonical session、Dashboard PTY 页面。
- Prompt cache 依赖同一 session 复用 backend agent；UI 变化不得重建历史或 toolset。

## 技术栈

- 前端：React 19、TypeScript、nanostores、TanStack Query、assistant-ui。
- 桌面：Electron Main/Preload、contextBridge、node:test/Vitest。
- 后端：Python FastAPI/Uvicorn、`tui_gateway`、SQLite。
- 终端能力：xterm.js；通信：REST + JSON-RPC WebSocket。

## 代表验证

- `apps/desktop/electron/backend-command.test.ts`
- `apps/desktop/electron/backend-ready.test.ts`
- `apps/desktop/electron/hardening.test.ts`
- `apps/desktop/src/hermes.test.ts`
- `tests/hermes_cli/test_serve_command.py`
- `npm run --prefix apps/desktop typecheck`

