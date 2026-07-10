# 项目架构

## 系统边界

Hermes Agent 的稳定中心是 Python Agent Core；CLI、消息 Gateway、TUI、Desktop、Web Dashboard 和 Kanban 通过不同入口复用它。Website 与 Bootstrap Installer 属于交付面，不进入对话循环。

```mermaid
flowchart LR
    User["用户"] --> CLI["hermes CLI"]
    User --> TUI["Ink TUI"]
    User --> Desktop["Electron Desktop"]
    User --> Web["Web Dashboard"]
    User --> Channels["消息平台"]
    User --> Installer["Bootstrap Installer"]
    User --> Website["Website"]

    CLI --> Core["AIAgent"]
    TUI --> RPC["tui_gateway"] --> Core
    Desktop --> Serve["hermes serve"] --> RPC
    Web --> Serve
    Channels --> Gateway["gateway/run.py"] --> Core
    Web --> Kanban["Kanban plugin/API"] --> Dispatcher["dispatcher / adapters"] --> Core

    Core --> Models["Model transports / providers"]
    Core --> Tools["Tools / Skills / Plugins / MCP"]
    Core --> State["Sessions / memory / config / SQLite"]
    Installer --> Runtime["Hermes runtime installation"]
    Website --> Docs["Static documentation artifacts"]
```

## 进程与协议

```mermaid
flowchart TB
    subgraph Node["Node / Browser / Electron"]
        Ink["ui-tui"]
        Renderer["Desktop Renderer"]
        Electron["Electron Main"]
        Dashboard["Web React"]
    end
    subgraph Python["Python"]
        Server["hermes serve/dashboard"]
        TuiGateway["tui_gateway"]
        Agent["AIAgent"]
        MsgGateway["Messaging Gateway"]
        Kanban["Kanban Dispatcher"]
    end

    Ink -->|"stdio JSON-RPC 或 WebSocket"| TuiGateway
    Renderer -->|"WebSocket JSON-RPC + REST"| Server
    Electron -->|"spawn / IPC"| Server
    Dashboard -->|"REST + WebSocket + PTY"| Server
    Server --> TuiGateway
    TuiGateway --> Agent
    MsgGateway --> Agent
    Kanban -->|"profile worker / external adapter"| Agent
```

## 关键所有权

| 领域 | Canonical owner | 不应该放入 |
|---|---|---|
| 对话循环、预算、工具调用 | `run_agent.py::AIAgent`、`agent/` | UI route 或平台 adapter |
| 工具注册 | `tools/registry.py`、`model_tools.py` | 每个调用面自建工具表 |
| Slash command 定义 | `hermes_cli/commands.py` | Telegram/Slack/Desktop 各自复制完整 registry |
| 消息平台生命周期 | `gateway/run.py`、`gateway/session.py` | Agent Core |
| TUI RPC | `tui_gateway/server.py` | Web/desktop 自建第二套聊天协议 |
| Desktop 主进程与安全桥 | `apps/desktop/electron/` | Renderer 直接访问 Node 权限 |
| Dashboard API/PTY | `hermes_cli/web_server.py`、`pty_bridge.py` | React 页面中实现 Python 状态 |
| Kanban 状态 | `hermes_cli/kanban_db.py` SQLite | Dashboard 本地状态作为真相 |

## 修改影响

- 改 `AIAgent`、transport 或 tool schema：更新 Agent Core，并检查 CLI/Gateway/TUI/Kanban 消费方。
- 改 JSON-RPC method/event：更新 TUI、Desktop/Web consumer 和共享传输契约。
- 改 profile/config：检查 CLI、Gateway、Kanban worker、Desktop multi-profile。
- 改 WebSocket/PTY/auth：检查 Desktop 与 Web Dashboard 的不同使用路径。
- 改 package/进程边界：更新本页两张图和功能地图。

## 证据入口

- `run_agent.py`、`model_tools.py`、`tools/registry.py`
- `gateway/run.py`、`gateway/session.py`
- `tui_gateway/server.py`、`ui-tui/src/entry.tsx`
- `hermes_cli/web_server.py`、`apps/desktop/electron/`、`web/src/`
- `hermes_cli/kanban_db.py`、`plugins/kanban/dashboard/`
