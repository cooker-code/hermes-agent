# 日志规范

shared 包不直接写日志文件。它可以提供错误对象和状态，但展示、toast、console 输出属于 consumer。

- 不记录 token、query auth 参数或完整 WebSocket URL。
- 需要展示 URL 时，调用方必须先做脱敏。
- 错误信息保持短句，附带 method/request id 即可。
