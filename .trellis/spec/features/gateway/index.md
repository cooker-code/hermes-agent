# Gateway

Gateway 让 Telegram、Discord、Slack、WhatsApp、Weixin、Feishu、Matrix、Email、SMS、HTTP API/Webhook 等入口复用 Agent Core。它没有统一项目内前端；第三方消息客户端就是用户界面，平台 adapter 是接入层。

```mermaid
flowchart LR
    Client["第三方消息客户端"] --> Adapter["BasePlatformAdapter"]
    Adapter --> Runner["GatewayRunner"]
    Runner --> Auth["Authz / Pairing"]
    Runner --> Session["SessionStore"]
    Runner --> Agent["AIAgent cache"]
    Agent --> Core["Agent Core"]
    Core --> Stream["GatewayStreamConsumer"]
    Stream --> Delivery["DeliveryRouter"]
    Delivery --> Adapter
    Session --> DB["state.db + sessions.json mirror"]
```

## 阅读顺序

1. [平台接入层](./platform-adapters.md)
2. [后端、状态与配置](./backend.md)
3. [消息与重启时序](./flows.md)

## 边界

- Gateway 拥有平台生命周期、授权、pairing、busy/queue、session routing、stream/delivery。
- Agent Core 拥有模型/tool turn；adapter 不复制 Agent 逻辑。
- Slash command canonical registry 在 `hermes_cli/commands.py`，平台 menu/help 从它派生。
- 长驻 session 的 agent cache 保护 prompt cache；错误处理不得无条件驱逐。

## 技术栈与验证

- Python asyncio、contextvars、thread executor、aiohttp/httpx/websockets、平台 SDK、SQLite。
- `python -m pytest tests/gateway -q`
- `tests/gateway/test_session_context_inheritance.py`
- `tests/gateway/test_internal_event_bypass_pairing.py`
- `tests/gateway/test_queue_command.py`
- `tests/gateway/test_fallback_eviction.py`

