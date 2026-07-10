# Gateway 后端、状态与配置

## 编排组件

```mermaid
classDiagram
    class GatewayRunner
    class GatewayAuthorizationMixin
    class GatewayKanbanWatchersMixin
    class GatewaySlashCommandsMixin
    class SessionStore
    class DeliveryRouter
    class HookRegistry
    class PairingStore
    class BasePlatformAdapter
    GatewayAuthorizationMixin <|-- GatewayRunner
    GatewayKanbanWatchersMixin <|-- GatewayRunner
    GatewaySlashCommandsMixin <|-- GatewayRunner
    GatewayRunner *-- SessionStore
    GatewayRunner *-- DeliveryRouter
    GatewayRunner *-- HookRegistry
    GatewayRunner *-- PairingStore
    GatewayRunner *-- BasePlatformAdapter
```

`gateway/run.py::GatewayRunner.start()/stop()` 管 adapter；`_handle_message()` 是统一入站 chokepoint；`_handle_message_with_agent()` 处理 session；`_run_agent()`/`_run_agent_inner()` 解析 config、复用/构造 `AIAgent` 并桥接 stream/approval/clarify callbacks。

## 状态所有权

| 状态 | Owner |
|---|---|
| 对话与 gateway route | `~/.hermes/state.db`、`SessionDB/AsyncSessionDB` |
| route compatibility mirror | `sessions.json`；默认写，可用 `gateway.write_sessions_json:false` 关闭 |
| active adapters/agents/pending/queue/cache/leases | `GatewayRunner` 内存 |
| DM pairing | profile-aware PairingStore JSON |
| voice mode | `~/.hermes/gateway_voice_mode.json` |
| PID/lock/status/drain/restart marker | gateway runtime files |

state.db 失败时 Gateway 可降级运行，但 resume/history/search 会 warning 并失效。`sessions.json` 是 downgrade/外部工具兼容，不是主存储。

## 配置优先级

`load_gateway_config()` 当前读取：环境变量 > `~/.hermes/config.yaml` > legacy `~/.hermes/gateway.json` > built-in defaults。非 secret 应写 config.yaml；平台 token/API key 可用 `.env`/env bridge。

重要键包括 `platforms`/`gateway.platforms`、`session_reset`、`quick_commands`、`streaming`、group/thread session 维度、并发上限、profile multiplex、unauthorized DM、silence filter、sessions mirror 和 home channel。顶层 `platforms` 在 adapter 合并时覆盖 nested legacy 配置。

## Busy、Cache 与错误

- `_handle_message()` 先 reset ContextVars，防止并发 delivery 串 session。
- 同 session busy mode 可 interrupt/queue；`/queue` 是 FIFO，与单槽 pending follow-up 不同。
- agent cache 只有 signature、session id、state.db message_count 一致才复用；配置或跨进程消息变化时 soft evict。
- 失败 turn 不无条件驱逐 cache，以保留 provider fallback 和 prompt cache。
- adapter connect timeout 后进入 failed platforms，由 watcher 重连。
- Matrix 等不支持同样 cursor/edit 行为的平台由 stream consumer 特判降级。

