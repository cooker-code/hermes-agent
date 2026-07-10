# Design

`index.md` 给 Gateway 功能全景，`platform-adapters.md` 说明接入协议，`backend.md` 说明 run/session/hooks/commands，`flows.md` 说明普通消息、slash、附件和错误时序。

证据入口：`gateway/run.py`、`gateway/session.py`、`gateway/platforms/`、`hermes_cli/commands.py` 和 gateway tests。至少包含 adapter 类关系、消息数据流、session 状态和两类时序图。
