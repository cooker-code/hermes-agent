# 目录结构

`apps/shared/src/` 是小型 TypeScript transport library：

- `json-rpc-gateway.ts`：JSON-RPC client、request id、event、connection state。
- `websocket-url.ts`：Hermes WebSocket URL 构造、auth 参数、重鉴权错误。
- `index.ts`：唯一公共 export 入口。

规则：

- 新公共 API 必须从 `index.ts` re-export。
- 不放 React 组件、不放 Electron main 逻辑、不放 dashboard 页面逻辑。
- 不 import desktop/web 内部路径，保持双向依赖隔离。
