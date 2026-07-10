# Gateway 平台接入层

`gateway/platforms/base.py::BasePlatformAdapter` 定义生命周期和消息合同：adapter 把平台入站数据归一成 `MessageEvent`，用 `set_message_handler()` 交给 runner；发送返回 `SendResult`。

```mermaid
classDiagram
    class BasePlatformAdapter {
      <<abstract>>
      +start()
      +stop()
      +send_message()
      +edit_message()
      +set_message_handler()
    }
    class MessageEvent
    class SendResult
    class TelegramAdapter
    class DiscordAdapter
    class SlackAdapter
    class APIServerAdapter
    class WebhookAdapter
    BasePlatformAdapter <|-- TelegramAdapter
    BasePlatformAdapter <|-- DiscordAdapter
    BasePlatformAdapter <|-- SlackAdapter
    BasePlatformAdapter <|-- APIServerAdapter
    BasePlatformAdapter <|-- WebhookAdapter
    BasePlatformAdapter --> MessageEvent
    BasePlatformAdapter --> SendResult
```

HTTP 也作为 adapter 实现：`gateway/platforms/api_server.py::APIServerAdapter` 提供 OpenAI-compatible/session APIs，`gateway/platforms/webhook.py::WebhookAdapter` 接收 webhook。

## Adapter 职责

- 平台 SDK 登录、收取 event、媒体下载/上传、typing、send/edit/delete 能力。
- 映射稳定 `platform/chat_id/user_id/thread_id/message_id`，不决定 session key 策略。
- 声明是否支持编辑；不支持时 streaming consumer fallback 为普通最终 send。
- 错误文本在回用户前脱敏；平台原始 exception 可进入日志。

## 授权边界

- 外部用户消息先过 allowlist/DM pairing；group 默认对未授权消息静默。
- internal event 可以绕过用户授权，但不能触发 pairing，也不能打断繁忙 session。
- 无 `user_id` 的平台仍可使用 chat-scoped allowlist，不能默认全放行。
- Pairing 有 rate limit/lockout，存储 profile-aware JSON。

## 新增平台检查

新增 adapter 时覆盖 lifecycle、归一化 ID、thread/reply、媒体、send/edit fallback、授权、重连、shutdown 和统一 command registry；不要在 adapter 中创建第二套 session/Agent cache。

