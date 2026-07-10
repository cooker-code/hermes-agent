# 建立全局 Spec 导航与项目架构图

## Goal

建立 `.trellis/spec/` 的全局知识入口，让读者先通过图表理解 Hermes 的系统边界、运行面、package、功能域、技术栈和跨进程传输，再进入包级实现 Spec。

## Requirements

- 更新 `.trellis/config.yaml` package 映射，纳入 `website/` 和真实新增 spec layer。
- 重构 `.trellis/spec/guides/index.md` 为全项目导航，同时保留 thinking guides。
- 新增 `project-architecture.md`、`functional-map.md`、`technology-stack.md`、`runtime-surfaces-and-transports.md`。
- 明确分开后端、前端、原生层和共享传输，不把不同聊天表面或不同 CLI 概念混写。
- 使用系统上下文图、进程图、package 依赖图、技术栈图、入口数据流图和关键跨面时序图。

## Acceptance Criteria

- [ ] 新读者能从 guides index 在两级导航内到达所有 package/layer Spec。
- [ ] 全局图使用真实入口、进程和协议，并引用代表源码/测试。
- [ ] 前端、后端、原生与共享技术栈有独立章节和清晰边界。
- [ ] package context 命令能发现最终 package/layer 索引。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
