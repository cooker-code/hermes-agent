# TUI

TUI 是 React + 自研 Ink 的终端界面，Python `tui_gateway` 负责 session、命令、工具和 Agent。standalone 默认通过 stdio JSON-RPC 启动 Python 子进程；也可 attach 到已运行的 WebSocket gateway。

```mermaid
flowchart LR
    User["终端用户"] --> Ink["ui-tui React / Ink"]
    Ink --> Client["GatewayClient"]
    Client -->|"默认: spawn + stdio"| Entry["python -m tui_gateway.entry"]
    Client -->|"可选 attach: WebSocket"| WS["/api/ws"]
    Entry --> Server["tui_gateway.server"]
    WS --> Server
    Server --> Agent["AIAgent"]
    Server --> DB["SessionDB"]
```

## 阅读顺序

1. [前端](./frontend.md)
2. [后端与传输](./backend.md)
3. [交互时序](./flows.md)

## 边界

- TypeScript 拥有屏幕、输入、prompt UI、局部 transcript 视图和 terminal 恢复体验。
- Python 拥有 session、slash command fallback、Agent/tool 执行和 canonical 持久化。
- Dashboard `/chat` 嵌入真实 TUI PTY；这不改变 standalone TUI 的 stdio 主路径。

## 技术栈与验证

- React 19、TypeScript、nanostores、自研 `@hermes/ink`、Node TTY/ANSI。
- Python、newline JSON-RPC、WebSocket、pytest/Vitest/ESLint。
- `npm run --prefix ui-tui typecheck`
- `npm test --prefix ui-tui`
- `python -m pytest tests/tui_gateway -q`

