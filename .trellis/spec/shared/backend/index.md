# @hermes/shared 后端契约规范

`@hermes/shared` 没有 Python server，也没有数据库。这里的 backend 指跨桌面和 dashboard 的传输契约：JSON-RPC client、WebSocket URL 解析、鉴权参数和连接错误类型。

## 规范索引

| 文件 | 内容 |
|---|---|
| [directory-structure](./directory-structure.md) | transport library 目录边界 |
| [error-handling](./error-handling.md) | 连接、重鉴权、关闭错误 |
| [quality-guidelines](./quality-guidelines.md) | typecheck 和 consumer 验证 |
| [logging-guidelines](./logging-guidelines.md) | 日志与错误信息边界 |
| [database-guidelines](./database-guidelines.md) | 本包无数据库的约束 |
