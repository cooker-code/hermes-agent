# Hermes Agent Spec 阅读入口

这套 Spec 首先给人阅读，其次才给工具加载。第一次了解项目时不要从 Python、React 或 package 名开始；先选择你关心的功能。

```mermaid
flowchart LR
    Home["Spec 首页"] --> Map["功能地图"]
    Map --> Core["Agent Core"]
    Map --> Kanban["Kanban"]
    Map --> Gateway["Gateway"]
    Map --> TUI["TUI"]
    Map --> Desktop["Desktop"]
    Map --> Web["Web Dashboard"]
    Map --> Installer["Bootstrap Installer"]
    Map --> Website["Website"]
    Home --> Architecture["全局架构与技术栈"]
    Home --> Engineering["跨模块工程契约"]
```

## 按功能阅读

| 我想了解 | 从这里开始 | 主要实现 |
|---|---|---|
| 一次对话如何运行 | [Agent Core](./features/agent-core/index.md) | `run_agent.py`、`agent/`、`model_tools.py` |
| 看板任务如何创建、派发和完成 | [Kanban](./features/kanban/index.md) | `hermes_cli/kanban*.py`、`plugins/kanban/dashboard/` |
| Telegram/Discord/Slack 消息如何进入系统 | [Gateway](./features/gateway/index.md) | `gateway/run.py`、`gateway/session.py`、`gateway/platforms/` |
| 终端聊天如何渲染与调用 Python | [TUI](./features/tui/index.md) | `ui-tui/`、`tui_gateway/` |
| 桌面应用如何启动后端并聊天 | [Desktop](./features/desktop/index.md) | `apps/desktop/`、`apps/shared/`、`hermes serve` |
| 浏览器管理页和嵌入 TUI 如何工作 | [Web Dashboard](./features/web-dashboard/index.md) | `web/`、`hermes_cli/web_server.py` |
| 安装、更新和修复如何执行 | [Bootstrap Installer](./features/bootstrap-installer/index.md) | `apps/bootstrap-installer/` |
| 文档站如何生成和发布 | [Website](./features/website/index.md) | `website/` |

完整模块关系见 [功能地图](./features/index.md)。跨模块总览见 [项目架构](./architecture/project-overview.md)，技术选择见 [技术栈](./architecture/technology-stack.md)。

## 阅读一个功能的固定顺序

1. 读模块 `index.md`：用户目标、边界、整体架构和入口。
2. 读 `frontend.md`、`backend.md` 或模块实际采用的接入层文档。
3. 读 `flows.md`：用户视角和真实方法调用时序。
4. 看源码与测试证据表，定位实现和验证命令。

## 跨模块工程契约

- [共享传输](./engineering/shared-transports.md)：JSON-RPC、WebSocket、PTY、stdio 的使用者和边界。
- [Spec 治理](./engineering/spec-governance.md)：何时必须更新 Spec、检查内容和允许的无影响声明。
- [GitHub 二开工作流](./hermes-python/governance/github-fork-workflow.md)：`develop` 二开与只读 `upstream/main`。

## 技术规则入口

功能文档说明“系统如何工作”。旧 package/layer 文档保留为“如何修改代码”的工程规则：

- [Python 后端规则](./hermes-python/backend/index.md)
- [项目治理规则](./hermes-python/governance/index.md)
- [开发思考指南](./guides/index.md)

修改功能设计、接口、配置、状态、调用链或技术栈时，必须同时更新对应功能 Spec 和图表。
