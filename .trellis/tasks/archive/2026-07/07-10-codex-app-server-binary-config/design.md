# 支持配置 Codex app-server 二进制：技术设计

## 范围

只增加 `config.yaml -> model.codex_bin` 的读取和传播；不增加环境变量，不改变 Codex transport 协议、thread/session 生命周期或 runtime 选择规则。

## 改动前：用户视角

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant Config as profile config.yaml
    participant CLI as hermes runtime status
    participant Runtime as Codex app-server runtime

    User->>Config: 设置 openai_runtime=codex_app_server
    User->>CLI: 检查或启动 profile
    CLI->>CLI: 在 PATH 查找 codex
    alt PATH 中没有 codex
        CLI-->>User: 报告 Codex CLI 不可用
    else 状态检查碰巧通过
        CLI->>Runtime: 启动默认 codex
        Runtime-->>User: 使用 PATH 中的二进制
    end
```

## 改动前：方法调用视角

```mermaid
sequenceDiagram
    autonumber
    participant Apply as codex_runtime_switch.apply()
    participant Check as check_codex_binary_ok()
    participant Turn as run_codex_app_server_turn()
    participant Session as CodexAppServerSession()

    Apply->>Check: check_codex_binary_ok()
    Check->>Check: check_codex_binary("codex")
    Turn->>Session: CodexAppServerSession(cwd=...)
    Session->>Session: codex_bin 默认 "codex"
```

## 改动后：用户视角

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant Config as profile config.yaml
    participant CLI as hermes runtime status
    participant Runtime as Codex app-server runtime

    User->>Config: 设置 model.codex_bin=/Applications/.../codex
    User->>CLI: 检查或启动 profile
    CLI->>CLI: 用配置路径检查版本
    alt 路径可执行
        CLI-->>User: 展示路径与版本
        CLI->>Runtime: 用同一路径启动 app-server
        Runtime-->>User: 返回模型响应
    else 路径不可用
        CLI-->>User: 展示配置路径和修复提示
    end
```

## 改动后：方法调用视角

```mermaid
sequenceDiagram
    autonumber
    participant Config as load_config()
    participant Init as agent_init.init_agent()
    participant Apply as codex_runtime_switch.apply()
    participant Turn as run_codex_app_server_turn()
    participant Session as CodexAppServerSession

    Config-->>Init: model.codex_bin
    Init->>Init: strip + agent.codex_bin
    Config-->>Apply: model.codex_bin
    Apply->>Apply: check_codex_binary_ok(codex_bin)
    Turn->>Session: CodexAppServerSession(codex_bin=agent.codex_bin or "codex")
    Session->>Session: spawn configured binary
```

## 兼容与回滚

- 未配置或只包含空白字符：agent 保存 `None`，所有调用回退到 `codex`。
- 配置错误路径：检查失败并明确报告，不回退到 PATH，避免“检查 A、实际启动 B”。
- 回滚只需删除 `model.codex_bin` 和对应传播代码；现有 `openai_runtime` 配置不变。
