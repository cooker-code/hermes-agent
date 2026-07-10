# 重构 Agent Core 与通用运行时功能 Spec

## Goal

按“用户发起一次对话后系统怎样运行”的功能视角，说明 Agent Core、模型传输、工具/技能/插件、会话与记忆、委托、Goal 和 Cron，不再把它们埋在泛化 Python 技术规范中。

## Reader Value

- 先理解一次对话的端到端链路，再按需要深入运行循环、状态和扩展机制。
- 清楚哪些能力属于窄核心，哪些通过 tool、skill、plugin、MCP 或 provider 扩展。

## Deliverables

- `.trellis/spec/features/agent-core/index.md`
- `.trellis/spec/features/agent-core/runtime-and-models.md`
- `.trellis/spec/features/agent-core/state-and-extensions.md`
- 每篇都引用真实源码与测试；关键链路使用组件图、类图、状态图和时序图。

## Acceptance Criteria

- [x] 入口、Agent loop、provider/transport、tool call、compression 和 error/fallback 可顺序阅读。
- [x] Session/context/memory、Goal/delegation/Cron 的 owner、存储和生命周期清楚。
- [x] tool/toolset、skill、plugin、MCP 的边界和 Footprint Ladder 一致。
- [x] Mermaid 可解析，代表测试与修改触发点完整。

## Out of Scope

- 不逐个复制所有 provider、tool 或 plugin 实现。
