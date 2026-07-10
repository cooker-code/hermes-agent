# 错误处理

`@hermes/shared` 的错误应该表达 transport 状态，不表达具体 UI 操作。

- 重鉴权使用 `GatewayReauthRequiredError` 和 `isGatewayReauthRequired()`。
- 连接关闭、未连接、connect error 的文案由调用方注入，避免 library 绑定某个 UI。
- URL 解析失败要返回可操作错误，不能吞掉后让 WebSocket 在更远处失败。

参考：`apps/shared/src/json-rpc-gateway.ts`、`apps/shared/src/websocket-url.ts`。
