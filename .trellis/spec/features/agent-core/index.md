# Agent Core

Agent Core 是所有运行面复用的窄腰：它把一次用户 turn 变成稳定 system prompt、模型请求、工具循环、压缩/重试/fallback 和持久化结果。它不拥有 CLI、消息平台或 React UI。

```mermaid
flowchart LR
    Hosts["CLI / Gateway / TUI / Cron / ACP / Batch"] --> Agent["run_agent.py::AIAgent"]
    Agent --> Init["agent_init.init_agent()"]
    Agent --> Loop["conversation_loop.run_conversation()"]
    Loop --> Transport["ProviderTransport registry"]
    Loop --> Tools["ModelTools + ToolExecutor"]
    Loop --> State["SessionDB / Memory"]
    Loop --> Compress["Context compression"]
    Transport --> Providers["Chat Completions / Responses / Anthropic / Bedrock"]
    Tools --> Registry["tools/registry.py"]
```

## 阅读顺序

1. [运行时与模型](./runtime-and-models.md)
2. [状态、扩展和错误](./state-and-extensions.md)

## 核心不变量

- 同一 conversation 的 system prompt 字节稳定；恢复时优先使用 SessionDB snapshot。
- 消息严格交替，interrupt/finalize 必须闭合未完成 tool tail。
- tool schema 是每次模型调用的永久成本；新能力优先 CLI+skill/service-gated/plugin/MCP。
- `AIAgent` 是稳定 façade，真实实现分布在 `agent/` 模块，不继续膨胀 god-file。
- JSON session snapshot 是兼容/诊断副本，SQLite 才是 canonical session store。

## 技术栈与验证

- Python 3.11-3.13、provider SDK、httpx、SQLite/FTS5/WAL、thread/async bridge、pytest。
- `python -m pytest tests/agent tests/test_hermes_state.py -q`
- `tests/agent/test_skill_commands_reload.py::test_does_not_invalidate_prompt_cache_snapshot`
- `tests/agent/test_close_interrupted_tool_sequence.py`
- `tests/agent/test_turn_finalizer_final_response_persistence.py`
- `tests/agent/transports/`

