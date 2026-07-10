# 重构 Shared Transport Spec

## Goal

把 `@hermes/shared` 明确建模为无 UI、无数据库的跨前端传输契约库，消除 frontend/backend 模板重复。

## Requirements

- 将现有 `shared/frontend` 与 `shared/backend` 的有效内容合并到 `shared/transport`。
- 覆盖 `JsonRpcGatewayClient`、pending request、event dispatch、connection state、close/error/timeout 和 WebSocket/OAuth URL resolution。
- 配置 client 继承类图、request/event 时序、连接状态图和 OAuth ticket fallback 时序。
- 标明 Desktop/Web consumer、TUI 不复用该 client 的真实原因和测试覆盖缺口。

## Acceptance Criteria

- [ ] 不再出现不适用的 React component/hook/database 规范。
- [ ] public contract、错误不变量和消费方关系有源码与测试证据。
- [ ] 旧索引链接迁移完成，无孤儿或重复 Spec。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
