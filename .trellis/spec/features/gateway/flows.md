# Gateway 关键时序

## 用户视角：消息处理

```mermaid
sequenceDiagram
    autonumber
    actor User as 平台用户
    participant Platform as Telegram/Discord/Slack 等
    participant Gateway as Hermes Gateway
    participant Agent as Agent Core

    User->>Platform: 发送消息
    Platform->>Gateway: 归一化 MessageEvent
    Gateway->>Gateway: 授权/pairing/slash/busy/session gate
    alt 未授权或需要 pairing
        Gateway-->>Platform: pairing 提示或 group 静默
    else 可处理
        Gateway->>Agent: 执行 session turn
        loop 处理期间且平台支持
            Agent-->>Platform: typing/stream edit/tool progress
        end
        alt 成功
            Agent-->>Platform: 最终消息
            Platform-->>User: 展示回复
        else 失败
            Gateway-->>Platform: 脱敏错误或恢复提示
        end
    end
```

## 方法视角：真实调用链

```mermaid
sequenceDiagram
    autonumber
    participant Adapter as BasePlatformAdapter handler
    participant Handle as GatewayRunner._handle_message()
    participant Session as SessionStore
    participant Run as _run_agent_inner()
    participant Cache as _agent_cache
    participant Agent as AIAgent.run_conversation()
    participant Stream as GatewayStreamConsumer
    participant Delivery as DeliveryRouter

    Adapter->>Handle: MessageEvent
    Handle->>Handle: reset ContextVars + hook/auth/slash/busy
    Handle->>Session: get_or_create_session(source)
    Session-->>Handle: SessionEntry
    Handle->>Run: message + session + config
    Run->>Cache: compare signature/session/message_count
    alt cache hit
        Cache-->>Run: reuse AIAgent
    else miss/stale
        Run->>Run: construct AIAgent + callbacks
        Run->>Cache: store agent
    end
    Run->>Agent: run_conversation()
    loop callbacks
        Agent-->>Stream: delta/status/tool
        Stream->>Delivery: edit 或 send fallback
        Delivery->>Adapter: platform operation
    end
    Agent-->>Run: final result
    Run->>Session: persist route / rotated child session id
```

## 重启与 drain

```mermaid
stateDiagram-v2
    [*] --> running
    running --> draining: planned stop/restart
    draining --> stopped: active agents 完成
    draining --> interrupted: drain timeout
    interrupted --> stopped: interrupt + resume_pending marker
    stopped --> starting: supervisor restart
    starting --> running: adapters/session routing ready
    starting --> recovering: 发现 resume_pending
    recovering --> running: 合成恢复 internal event
```

真实新入站消息在恢复期间排队；internal recovery event 不触发 pairing、不打断 busy turn。

