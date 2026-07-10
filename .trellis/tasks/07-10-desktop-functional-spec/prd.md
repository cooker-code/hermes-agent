# 建立 Desktop 前后端功能 Spec

## Goal

从桌面用户启动、连接、聊天和多 profile 使用路径说明 Renderer、Electron Main/Preload、共享 transport 与 Python `hermes serve`。

## Deliverables

- `.trellis/spec/features/desktop/index.md`
- `.trellis/spec/features/desktop/frontend.md`
- `.trellis/spec/features/desktop/backend.md`
- `.trellis/spec/features/desktop/flows.md`

## Acceptance Criteria

- [ ] Renderer、Main、Preload、shared client、Python backend owner 清晰分开。
- [ ] local/remote backend、IPC/REST、JSON-RPC、窗口/session/profile 生命周期有图。
- [ ] 安全边界、旧 runtime fallback、错误恢复和代表测试有真实证据。
- [ ] 前端与后端技术栈独立可读。
