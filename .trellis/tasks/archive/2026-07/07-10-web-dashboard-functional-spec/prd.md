# 建立 Web Dashboard 前后端功能 Spec

## Goal

按管理页面、嵌入 TUI Chat 和 plugin UI 三类用户路径说明 React Dashboard、Python server、REST/WS/PTY 和共享 transport。

## Deliverables

- `.trellis/spec/features/web-dashboard/index.md`
- `.trellis/spec/features/web-dashboard/frontend.md`
- `.trellis/spec/features/web-dashboard/backend.md`
- `.trellis/spec/features/web-dashboard/flows.md`

## Acceptance Criteria

- [x] route/page/query 状态与 Python API ownership 分开。
- [x] auth/profile、PTY/sidecar/events 三通道和 plugin load 有真实图表。
- [x] 明确 `/chat` 嵌入真实 TUI，不重写 transcript/composer。
- [x] typecheck、前后端测试、错误/fallback 和修改触发点完整。
