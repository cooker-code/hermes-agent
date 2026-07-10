# Web Dashboard 关键时序

## 用户视角：Dashboard Chat

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant Page as Dashboard /chat
    participant Terminal as xterm.js
    participant Backend as Python Web Server
    participant TUI as hermes --tui

    User->>Page: 打开 /chat
    Page->>Backend: mint ticket / 创建或 attach PTY
    Backend->>TUI: spawn terminal child
    TUI-->>Terminal: 终端画面 bytes
    User->>Terminal: 输入消息和按键
    Terminal->>TUI: PTY input bytes
    loop Agent 运行期间
        TUI-->>Terminal: ANSI 增量画面
        TUI-->>Page: sidecar tool/session event
    end
    alt child 正常存在
        Page-->>User: terminal + sidebar 同步更新
    else child EOF
        Backend-->>Page: close 4410
        Page-->>User: 显示终端已结束和重启入口
    end
```

## 方法视角：PTY 与事件镜像

```mermaid
sequenceDiagram
    autonumber
    participant Chat as ChatPage
    participant Pty as /api/pty
    participant Bridge as PtyBridge
    participant Child as hermes --tui
    participant Pub as /api/pub
    participant Events as /api/events
    participant Sidebar as ChatSidebar

    Chat->>Pty: connect(ticket, attach token)
    Pty->>Bridge: create_or_attach()
    Bridge->>Child: spawn/connect PTY
    par 终端主通道
        Child-->>Bridge: raw PTY bytes
        Bridge-->>Chat: raw PTY bytes
        Chat->>Bridge: key bytes / resize control frame
    and 辅助事件通道
        Child->>Pub: sidecar JSON event
        Pub->>Events: fanout(channel)
        Events-->>Sidebar: tool/session event
    end
```

## 管理页面请求

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant UI as React 管理页
    participant API as lib/api.ts
    participant Route as FastAPI endpoint
    participant Store as config/state/plugin owner

    User->>UI: 修改设置或管理资源
    UI->>API: REST request
    API->>Route: HTTP JSON
    Route->>Store: validate + read/write
    alt 成功
        Store-->>UI: normalized result
        UI-->>User: 更新页面与成功反馈
    else 校验或授权失败
        Route-->>UI: status + safe error
        UI-->>User: 显示原因，不伪装成功
    end
```

