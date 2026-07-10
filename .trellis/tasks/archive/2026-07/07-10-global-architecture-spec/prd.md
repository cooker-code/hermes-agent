# 建立功能优先的 Spec 总入口与治理

## Goal

建立给人阅读的 `.trellis/spec/index.md`，用功能地图进入 Agent Core、Kanban、Gateway、TUI、Desktop、Web Dashboard、Installer、Website；技术栈和跨模块规则作为第二入口。

## Deliverables

- `.trellis/spec/index.md`、`.trellis/spec/features/index.md`
- `.trellis/spec/architecture/project-overview.md`
- `.trellis/spec/architecture/technology-stack.md`
- `.trellis/spec/engineering/shared-transports.md`
- `.trellis/spec/engineering/spec-governance.md`
- 轻量可执行的链接、占位和 Mermaid 检查脚本。

## Acceptance Criteria

- [x] 两级导航能到达八个功能模块和全局架构/工程入口，不要求读者先理解 package/layer。
- [x] 全局架构、运行面、前端/后端/原生技术栈和跨进程协议有真实图表。
- [x] Shared transport 不再作为孤立模板，而是说明 Desktop/Web/TUI 消费关系。
- [x] Spec 更新触发、`spec-impact: none` 边界、链接/图表检查可执行。
- [x] package context 与人类导航并存且不互相复制。
