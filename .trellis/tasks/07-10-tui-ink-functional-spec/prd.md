# 重构 TUI 与 Ink Spec

## Goal

完整说明 TUI 的 gateway transport、状态/事件/UI 组合，以及自研 Hermes Ink 的渲染与终端输入输出管线。

## Requirements

- TUI 覆盖 spawn Python stdio 与 attach WebSocket 双模式、启动事件缓冲、store 分区、prompt/slash 和 gateway event mapping。
- Ink 覆盖 React Reconciler、Yoga layout、Screen typed buffers、frame diff、TTY output、backpressure、宽字符、selection/focus/mouse/input。
- 配置 TUI 组件/数据流图、GatewayClient 类图、prompt/slash 时序；Ink 渲染类图、frame 时序、输入时序和 alt-screen 状态图。
- 记录不能从 `entry-exports.ts` 重导出 `ink-text-input` 等关键不变量与代表回归测试。

## Acceptance Criteria

- [ ] TUI 与 Python `tui_gateway` 的 owner 边界、双 transport 和事件回放可通过图理解。
- [ ] Ink 被准确描述为终端 runtime，而不是普通组件库。
- [ ] 性能、宽字符、backpressure、selection 和终端状态不变量均有测试证据。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
