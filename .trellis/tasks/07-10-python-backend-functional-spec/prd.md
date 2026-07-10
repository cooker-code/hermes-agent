# 重构 Python 后端功能 Spec

## Goal

把 Python 后端 Spec 从零散开发规则升级为源码可验证的功能设计知识库，覆盖核心运行面、扩展系统、状态所有权和关键时序。

## Requirements

- 覆盖 CLI、Agent loop、prompt/cache、provider/transport、session/context/memory、tools/toolsets/MCP、plugins/skills、gateway/platform、Dashboard/TUI RPC/ACP、cron、goals/delegation/Kanban、自我改进、配置/存储/打包/质量。
- 修正已确认的 CLI 注册表、Agent 委托、平台 deferred loading、dashboard audit 存储等事实偏差。
- 每个主要功能域包含职责、非目标、入口、核心类/方法、数据 owner、fallback/兼容、扩展点、测试和更新触发。
- 配置 AIAgent、Provider、Plugin、Gateway、Cron 类图，Session/Kanban ER 图，以及 CLI/Gateway/Tool/Cron/Kanban/ACP 时序图。
- providers/platforms/plugins/skills 采用协议和代表实现级覆盖，不逐个复制同构实现。

## Acceptance Criteria

- [ ] backend index 不再包含模板定位，且完整导航全部后端功能域。
- [ ] 重要结论均有真实文件、符号或测试证据。
- [ ] 图表能表达静态结构、数据所有权和动态调用，Mermaid 可解析。
- [ ] 现有有效专项知识被保留并移入清晰场景目录或合适专题。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
