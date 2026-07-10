# Agent Core 状态、扩展与错误

## Canonical 状态

| 状态 | Owner | 规则 |
|---|---|---|
| sessions/messages/FTS | `~/.hermes/state.db`、`SessionDB/AsyncSessionDB` | SQLite WAL；应用层 bounded busy retry |
| system prompt snapshot | `state.db.sessions.system_prompt` | 恢复时逐字节复用；DB failure warning 后本 turn 重建 |
| 当前 turn messages/budget/usage | `AIAgent` 内存 | finalize 后写入 DB |
| 长期记忆 | `MEMORY.md`/`USER.md` 的 `MemoryStore`，或 `MemoryManager` provider | provider 可插拔 |
| JSON session snapshot | `sessions.write_json_snapshots` | 默认 false；仅兼容/诊断，不是主存储 |
| checkpoints | 可选 shadow repo | 由配置启用 |

## 配置

行为配置在 `~/.hermes/config.yaml`，凭据在 `~/.hermes/.env`。核心配置域包括 `model`、`custom_providers`、`fallback_model`、`toolsets/tools`、`compression`、`memory`、`sessions`、`approvals`、`checkpoints`、`auxiliary`。

## 工具与扩展

`model_tools.py::get_tool_definitions()` 形成发送给模型的 schema；`handle_function_call()` 是统一调用边界。`tools/registry.py` 无业务上层依赖，各 tool import 时注册。

```mermaid
flowchart TD
    Need["新增能力"] --> Existing{"现有代码可扩展?"}
    Existing -->|是| Extend["扩展现有代码"]
    Existing -->|否| CLI{"CLI + skill 可完成?"}
    CLI -->|是| Skill["CLI command + skill"]
    CLI -->|否| Gated{"有配置前置条件?"}
    Gated -->|是| Service["service-gated tool"]
    Gated -->|否| Niche{"第三方/小众?"}
    Niche -->|是| Plugin["standalone plugin"]
    Niche -->|否| MCP["MCP catalog"]
    MCP --> CoreTool["最后才考虑 core tool"]
```

并发工具只用于被判定为只读或写入不重叠路径的调用；否则 `execute_tool_calls_sequential()` 保持确定顺序。

## 错误与 fallback

1. `classify_api_error()` 把错误分类为 retry、credential refresh、transport reset、fallback、context 或 deterministic failure。
2. context/413 进入 `_compress_context()`，有次数上限；无进展时失败，不无限压缩。
3. content-policy 直接形成 blocked result，不重试相同 prompt。
4. fallback 只在符合原因和配置时激活，并保留 usage/iteration 约束。
5. tool guardrail 对重复无进展调用 halt。
6. interrupt 关闭未完成 tool 序列，保证下一条 user role 合法。

```mermaid
sequenceDiagram
    autonumber
    participant Loop as conversation_loop
    participant Classify as classify_api_error()
    participant Compress as compress_context()
    participant Fallback as _try_activate_fallback()
    participant Final as finalize_turn()

    Loop->>Classify: provider/tool error
    alt context overflow
        Classify-->>Compress: compress with bound
        Compress-->>Loop: reduced messages 或 no progress
    else retryable
        Classify-->>Loop: bounded retry/reset credential
    else fallback eligible
        Classify-->>Fallback: reason
        Fallback-->>Loop: next runtime 或 exhausted
    else deterministic/block
        Classify-->>Final: safe failure result
    end
```

## 修改影响

- 改 system prompt 构建/恢复：必须跑 prompt cache snapshot 和 resume 测试。
- 改 message normalization/finalizer：必须跑 role alternation、tool tail、Codex item restore。
- 改 transport：跑 transport contract 与真实 provider format conversion。
- 改 tool schema/guardrail：检查所有宿主以及 token/cost footprint。

