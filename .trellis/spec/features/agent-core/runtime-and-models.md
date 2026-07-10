# Agent Core 运行时与模型

## Façade 与真实实现

| 稳定入口 | 委托实现 | 职责 |
|---|---|---|
| `run_agent.py::AIAgent.__init__()` | `agent/agent_init.py::init_agent()` | provider/api mode、transport、tool schema、fallback、memory/compression |
| `AIAgent.run_conversation()` | `agent/conversation_loop.py::run_conversation()` | 一次 turn 的真实循环 |
| `AIAgent._invoke_tool()` | `agent/agent_runtime_helpers.py::invoke_tool()` | 单工具调用边界 |
| 工具批处理 | `agent/tool_executor.py` | 安全并发或串行执行 |
| turn 收口 | `agent/turn_finalizer.py::finalize_turn()` | 正常、失败、中断持久化 |

## 组合关系

```mermaid
classDiagram
    class AIAgent
    class ProviderTransport {
      <<abstract>>
      +preflight_kwargs()
      +create_completion()
      +normalize_response()
    }
    class ChatCompletionsTransport
    class ResponsesApiTransport
    class AnthropicTransport
    class BedrockTransport
    class IterationBudget
    class MemoryManager
    class ContextCompressor
    class SessionDB
    AIAgent *-- ProviderTransport
    AIAgent *-- IterationBudget
    AIAgent *-- MemoryManager
    AIAgent *-- ContextCompressor
    AIAgent --> SessionDB
    ProviderTransport <|-- ChatCompletionsTransport
    ProviderTransport <|-- ResponsesApiTransport
    ProviderTransport <|-- AnthropicTransport
    ProviderTransport <|-- BedrockTransport
```

## Turn 方法时序

```mermaid
sequenceDiagram
    autonumber
    participant Host as 宿主
    participant Agent as AIAgent.run_conversation()
    participant Loop as conversation_loop.run_conversation()
    participant Context as build_turn_context()
    participant DB as SessionDB
    participant Transport as ProviderTransport
    participant Provider as Model Provider
    participant Tools as ToolExecutor
    participant Final as finalize_turn()

    Host->>Agent: run_conversation(user_message)
    Agent->>Loop: delegate
    Loop->>Context: sanitize/history/memory/prompt
    Context->>DB: restore system prompt + messages
    DB-->>Context: snapshot 或 miss
    Context-->>Loop: TurnContext
    loop iteration budget 可用
        Loop->>Transport: preflight + create completion
        Transport->>Provider: provider request
        Provider-->>Transport: normalized response
        alt 有 tool calls
            Loop->>Tools: execute safe concurrent/sequential
            Tools-->>Loop: tool result messages
        else 最终文本
            Loop->>Final: finalize_turn(result)
            Final->>DB: persist closed turn
            Final-->>Host: final response
        end
    end
```

## Transport 决议

`agent/transports/base.py::ProviderTransport` 定义 transport 合同，`get_transport()`/`register_transport()` 管注册表。`api_mode` 支持 `chat_completions`、`codex_responses`、`anthropic_messages`、`bedrock_converse`、`codex_app_server`；未显式指定时按 provider/model 决议。

`codex_app_server` 是显式旁路，进入 `_run_codex_app_server_turn()`，不走默认 Hermes tool loop；不能把两种执行时序混写。

## 用户视角状态

```mermaid
stateDiagram-v2
    [*] --> turn_init
    turn_init --> model_call
    model_call --> tool_dispatch: tool calls
    tool_dispatch --> model_call: tool results
    model_call --> compress: context too large
    compress --> model_call: compressed
    model_call --> retry: retryable provider error
    retry --> model_call
    model_call --> fallback: provider/credential exhausted
    fallback --> model_call: activate fallback
    model_call --> finalize: final text
    tool_dispatch --> finalize: guardrail halt/interrupted
    finalize --> [*]
```

