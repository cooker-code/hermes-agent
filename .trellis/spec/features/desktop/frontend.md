# Desktop 前端与主进程

## Renderer

入口 `apps/desktop/src/app/desktop-controller.tsx` 组合连接、profile、session 和 UI。聊天提交由 `apps/desktop/src/app/session/hooks/use-prompt-actions/submit.ts::useSubmitPrompt()` 发起；共享状态按职责拆分：

| 状态 | Owner | 是否 canonical |
|---|---|---|
| 当前 gateway 与连接状态 | `apps/desktop/src/store/gateway.ts` | 否，可由 backend 重建 |
| 当前 session UI | `apps/desktop/src/store/session.ts` | 否，服务端 SessionDB 为准 |
| composer 草稿/附件 | `apps/desktop/src/store/composer*.ts` | 当前 UI 状态 |
| 查询缓存 | TanStack Query | 否 |

`apps/desktop/src/hermes.ts::HermesGateway` 继承 `apps/shared/src/json-rpc-gateway.ts::JsonRpcGatewayClient`，负责 request id、pending request、timeout、event dispatch 和断开时 reject-all。

## Electron Main 与 Preload

```mermaid
flowchart TB
    Renderer["Renderer: no Node"] --> Bridge["preload.ts contextBridge"]
    Bridge --> Allow["显式 IPC allowlist"]
    Allow --> Main["electron/main.ts"]
    Main --> Proc["backend process manager"]
    Main --> Safe["safeStorage / sensitive-file guard"]
    Proc --> Cmd["backend-command.ts"]
```

- Main 使用 `serveBackendArgs()` 启动 `hermes serve --host 127.0.0.1 --port 0`。
- 老 runtime 不支持 `serve` 时，`getBackendArgsForRuntime()` fallback 到 `dashboard --no-open`。
- `contextIsolation=true`、`nodeIntegration=false`、`sandbox=true`；Renderer 不直接访问文件系统和 Node。
- Preload 只能暴露 allowlist 内操作；密钥使用 `safeStorage`，敏感路径另有阻断。

## 连接状态

```mermaid
stateDiagram-v2
    [*] --> disconnected
    disconnected --> connecting: ensureActiveGatewayOpen()
    connecting --> ready: socket open + gateway.ready
    connecting --> retrying: spawn/connect/mint ticket 失败
    retrying --> connecting: bounded backoff
    ready --> reconnecting: socket close
    reconnecting --> ready: refresh URL 或重新 mint ticket
    reconnecting --> disconnected: 用户关闭或 profile 移除
```

OAuth WebSocket URL 不能长期缓存；重连时优先重新 mint 单次 ticket。loopback 模式可使用持久 token URL。

