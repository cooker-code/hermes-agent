# Design

以 `features/agent-core/index.md` 为人的入口；`runtime-and-models.md` 解释请求到模型/工具循环，`state-and-extensions.md` 解释持久状态和扩展面。至少配置系统组件图、AIAgent/transport 类关系、对话时序、工具调用时序、session 状态图。

源码证据以 `run_agent.py`、`agent/`、`model_tools.py`、`tools/registry.py`、`hermes_state.py`、`cron/` 和对应 tests 为准。旧 `hermes-python/backend` 页面保留为工程参考并链接到功能入口，不复制正文。
