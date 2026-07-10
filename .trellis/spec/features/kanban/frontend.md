# Kanban Dashboard 前端

`plugins/kanban/dashboard/dist/index.js` 是手写 plain IIFE，无独立构建步骤。它从 `window.__HERMES_PLUGIN_SDK__` 获取 React 和宿主 primitives，根组件为 `KanbanPage()`。

```mermaid
flowchart TB
    Page["KanbanPage"] --> Switch["BoardSwitcher"]
    Page --> Toolbar["BoardToolbar"]
    Page --> Columns["BoardColumns / Column / TaskCard"]
    Page --> Drawer["TaskDrawer / TaskDetail"]
    Drawer --> Runs["RunHistory / WorkerLog"]
    Page --> Orch["OrchestrationPanel"]
    Page --> Adapters["AgentAdapters / route policy"]
    Page --> Diag["Diagnostics"]
    Page --> SDK["Plugin SDK fetchJSON/buildWsUrl"]
```

## API 与状态

- REST base：`/api/plugins/kanban`。
- Events：`/api/plugins/kanban/events` WebSocket；cursor 增量到达后 250ms 合并 reload。
- 浏览器所选 board：localStorage `hermes.kanban.selectedBoard`；每个 REST/WS 请求显式携带 `board`，不被 CLI current board 覆盖。
- 拖拽使用 HTML5 drag/drop，并有 touch pointer fallback。
- Markdown 使用本地白名单 renderer/sanitizer，不信任 task 内容。

## 连接降级

```mermaid
stateDiagram-v2
    [*] --> loading
    loading --> ready: REST board loaded
    ready --> refreshing: WS event / user action
    refreshing --> ready: merged reload
    ready --> reconnecting: normal WS close
    reconnecting --> ready: exponential backoff <= 30s
    reconnecting --> auth_failed: close 1008
    auth_failed --> loading: 用户 reload / 重新认证
```

认证失败不能无限重连；UI 应提示 reload。任何拖拽只在 API commit 成功后成为 canonical 状态，失败时恢复并显示原因。

