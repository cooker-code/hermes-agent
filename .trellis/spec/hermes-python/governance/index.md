# Project Governance Spec

> 本层描述整个 Hermes Agent 仓库的协作与交付契约，不属于 Python 后端或任一前端技术栈。

## 导航

| Spec | 解决的问题 |
|---|---|
| [GitHub Fork 二开与 PR 工作流](./github-fork-workflow.md) | 官方只读 upstream、个人双基线、Issue 判定、功能 PR、同步、验证与回滚 |
| [Trellis 显式启用与 Hook 注入](./trellis-opt-in-workflow.md) | 默认不创建或询问 task，仅对已显式启用的活动 task 注入状态 |

## Quality Check

- 读取 live Git/GitHub 状态，不把易漂移的 SHA 当永久规则。
- 所有写命令显式限定个人仓库；官方写入必须另获授权。
- 命令签名、字段契约、错误矩阵、测试断言与流程图同时更新。
- 任何 remote、branch、Issue/PR、upstream sync 或 Spec gate 变化都要更新本层。
