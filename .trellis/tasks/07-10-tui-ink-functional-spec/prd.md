# 建立 TUI 与 Ink 前后端功能 Spec

## Goal

从终端用户输入到模型结果渲染说明 Ink UI、Python `tui_gateway`、stdio/WebSocket 双 transport、事件回放和自研 Ink runtime。

## Deliverables

- `.trellis/spec/features/tui/index.md`
- `.trellis/spec/features/tui/frontend.md`
- `.trellis/spec/features/tui/backend.md`
- `.trellis/spec/features/tui/flows.md`

## Acceptance Criteria

- [ ] Ink UI、Python backend、共享/非共享 transport 和状态 owner 清楚。
- [ ] prompt/slash、tool event、approval、stdio/WS attach 链路有真实时序。
- [ ] Yoga/layout、frame diff、TTY/input、宽字符、selection、backpressure 有证据。
- [ ] TypeScript/Python 技术栈与代表回归测试可执行。
