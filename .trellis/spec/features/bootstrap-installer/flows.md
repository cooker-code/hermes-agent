# Bootstrap Installer 关键时序

## 用户视角：安装

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant UI as Installer UI
    participant Rust as Tauri Rust
    participant Script as Install Script
    participant Disk as Hermes 安装目录

    User->>UI: 选择并开始安装
    UI->>Rust: start_bootstrap(options)
    Rust-->>UI: manifest event
    loop 每个 stage
        Rust->>Script: -Stage NAME -NonInteractive -Json
        Script->>Disk: 下载/安装/配置
        Script-->>Rust: JSON frame + exit code
        Rust-->>UI: stage/log event
    end
    alt 所有 stage 成功或跳过
        Rust-->>UI: complete
        UI-->>User: 显示成功并可启动 Desktop
    else 失败或取消
        Rust-->>UI: failed(error, log path)
        UI-->>User: 显示重试和打开日志入口
    end
```

## 方法视角：安装

```mermaid
sequenceDiagram
    autonumber
    participant Store as bootstrap store
    participant Cmd as start_bootstrap()
    participant Task as run_bootstrap()
    participant Resolve as install_script::resolve()
    participant Child as install.sh / install.ps1
    participant Event as Tauri bootstrap event

    Store->>Cmd: invoke(options)
    Cmd->>Cmd: lock AppState / reject duplicate
    Cmd->>Task: tokio::spawn
    Task->>Resolve: resolve(pin, cache, dev root)
    Resolve-->>Task: script path 或 error
    Task->>Child: -Manifest
    Child-->>Task: manifest JSON
    Task-->>Event: manifest
    loop manifest stages
        Task->>Child: -Stage NAME -NonInteractive -Json
        Child-->>Task: frames + exit status
        Task-->>Event: stage/log
    end
    Task-->>Event: complete 或 failed
    Task->>Cmd: clear BootstrapHandle
```

## 方法视角：更新交接

```mermaid
sequenceDiagram
    autonumber
    participant Desktop as 旧 Desktop
    participant Helper as hermes-setup --update
    participant Update as run_update()
    participant CLI as hermes CLI
    participant Platform as 平台安装器

    Desktop->>Helper: 启动稳定 helper 并退出
    Helper->>Update: start_update(pin)
    Update->>Update: acquire UPDATE_RUNNING + RAII marker
    Update->>Update: 等待旧进程释放文件
    Update->>CLI: hermes update --yes --gateway --force --branch pin
    alt 普通失败且可重试
        Update->>CLI: retry once
    else concurrent exit=2
        Update->>Update: 不做普通失败重试
    end
    Update->>CLI: hermes desktop --build-only（需要时）
    Update->>Platform: install/relaunch
    Update->>Update: Drop marker + release lock
```

