# Web Dashboard 前端

`web/src/App.tsx` 定义页面路由；REST 访问集中在 `web/src/lib/api.ts`。插件页面由 `web/src/plugins/registry.ts` 注册和加载，不能在 route root 隐藏新的控制器。

## Chat 页面

`web/src/pages/ChatPage.tsx` 挂载 xterm.js 并连接 `/api/pty`。终端主画面来自真实 TUI 的 PTY bytes；React ChatSidebar 只通过 `/api/events` 接收 sidecar 镜像，展示 session/tool 辅助信息。

```mermaid
flowchart TB
    ChatPage["ChatPage"] --> Xterm["xterm.js"]
    Xterm --> PTYClient["/api/pty client"]
    ChatPage --> Sidebar["ChatSidebar"]
    Sidebar --> EventClient["/api/events client"]
    App["App routes"] --> ChatPage
    App --> Admin["Settings / plugins / MCP / logs"]
    Admin --> API["lib/api.ts"]
```

## 前端状态边界

- React 状态是当前视图和请求缓存，不是 config/session 的 canonical owner。
- PTY attach token 标识一个可重连 terminal child；浏览器 socket 不是 child 生命周期本身。
- resize 必须编码为 PTY control frame，不能作为 JSON-RPC method 发送。
- Plugin UI 只能使用宿主 SDK 暴露的 API 和 primitives；运行时是否启用还受后端 gate 控制。

## 断线体验

普通 PTY socket 断开时，带 attach token 的 child 可在保活窗口继续运行；重连后重新绑定。child EOF 由服务端用 close code `4410` 表达，前端应显示 session 已结束而不是永久重连。

