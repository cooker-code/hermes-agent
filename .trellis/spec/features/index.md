# 功能地图

Hermes 不是单一聊天 CLI，而是多个用户运行面复用同一个 Agent Core，并通过不同 transport、session 和 delivery 层交付结果。

```mermaid
flowchart TB
    subgraph Surfaces["用户运行面"]
        CLI["CLI / classic UI"]
        TUI["TUI / Ink"]
        Desktop["Electron Desktop"]
        Web["Web Dashboard"]
        Platforms["Telegram / Discord / Slack / 其他平台"]
        KanbanUI["Kanban Dashboard"]
    end

    subgraph Orchestration["接入与编排"]
        TG["tui_gateway"]
        Serve["hermes serve / dashboard API"]
        Gateway["Messaging Gateway"]
        Kanban["Kanban Dispatcher"]
    end

    Core["Agent Core\nAIAgent + model transport + tools"]
    State["Session / Memory / Config / SQLite"]
    Extensions["Tools / Skills / Plugins / MCP"]

    CLI --> Core
    TUI --> TG --> Core
    Desktop --> Serve --> TG
    Web --> Serve
    Web --> TG
    Platforms --> Gateway --> Core
    KanbanUI --> Kanban --> Core
    Core --> State
    Core --> Extensions
```

## 九个 Spec 任务

| 功能 | 读者最常问的问题 | 实现边界 |
|---|---|---|
| [全局架构](../architecture/project-overview.md) | 项目有哪些运行面，如何组合？ | 根导航、进程、技术栈、共享契约 |
| [Agent Core](./agent-core/index.md) | 一次对话怎样调用模型和工具？ | 核心循环、模型、状态、扩展 |
| [Kanban](./kanban/index.md) | 看板 task 如何变成 worker run？ | Dashboard、API、DB、dispatcher、adapter |
| [Gateway](./gateway/index.md) | 平台消息怎样复用 Agent？ | adapter、session、command、delivery |
| [Desktop](./desktop/index.md) | Electron 怎样管理本地 backend？ | Renderer、Main/Preload、Python serve |
| [Installer](./bootstrap-installer/index.md) | 安装和更新怎样执行？ | React、Tauri/Rust、脚本/下载 |
| [TUI](./tui/index.md) | 终端输入怎样变成模型结果？ | Ink、JSON-RPC、tui_gateway |
| [Web Dashboard](./web-dashboard/index.md) | 管理 UI 与嵌入 TUI 如何共存？ | React、REST/WS/PTY、plugin |
| [Website](./website/index.md) | 文档怎样生成、构建和发布？ | Docusaurus、MDX、prebuild、CI |

## 不按“前端/后端”硬切的模块

- Gateway 的平台 adapter 是接入层，不是浏览器前端。
- Agent Core 没有独立前端；多个运行面调用它。
- Website 是静态内容产品，不调用运行时 Agent backend。
- Shared transport 不是用户功能，统一放在 [跨模块传输契约](../engineering/shared-transports.md)。
