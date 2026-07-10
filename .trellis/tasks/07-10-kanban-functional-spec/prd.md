# 建立 Kanban 前后端功能 Spec

## Goal

把 Kanban 作为完整产品功能说明，串联 Dashboard 前端、Plugin API、SQLite、dispatcher、workspace、worker route、Agent Adapter 和运行结果。

## Deliverables

- `.trellis/spec/features/kanban/index.md`
- `.trellis/spec/features/kanban/frontend.md`
- `.trellis/spec/features/kanban/backend.md`
- `.trellis/spec/features/kanban/flows.md`

## Acceptance Criteria

- [ ] 用户从看板操作到 task/run/worker 结果的链路可通过图快速理解。
- [ ] 前端组件与 API、后端表/方法、profile routing 和 adapter 生命周期分别说明。
- [ ] 状态迁移、claim/lease、日志、错误恢复和多 board 隔离有真实证据。
- [ ] 前后端技术栈、测试命令和 Spec 更新触发点明确。

## Out of Scope

- 不把 Gateway 消息平台或 Agent Core 通用循环重复写入 Kanban。
