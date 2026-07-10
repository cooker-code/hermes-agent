# 重构 Web Dashboard 功能 Spec

## Goal

独立说明 `web/` Dashboard 运行时，覆盖管理页面、嵌入式 TUI chat、profile/auth、插件运行时和浏览器到 Python 后端的多通道通信。

## Requirements

- 覆盖 routes/pages、REST auth 与 profile scope、TanStack Query 状态边界。
- 覆盖 `/chat` 的 PTY、sidecar、events 三通道，以及 xterm.js 嵌入真实 `hermes --tui` 的约束。
- 覆盖 dashboard plugin loader、SDK、持久挂载和插件前后端边界。
- 配置路由/插件组件图、REST 数据流、三通道 chat 时序和 plugin load 时序。
- 明确 Web Dashboard 不重新实现 TUI transcript/composer。

## Acceptance Criteria

- [ ] Web 前端技术栈、Python backend ownership 和传输边界分章说明。
- [ ] auth/profile、PTY chat 和 plugin runtime 有真实源码级图表。
- [ ] 关键结论引用 `web/`、`hermes_cli/web_server.py`、PTY bridge、插件 SDK 和代表测试。
- [ ] Web typecheck、针对性测试和 Mermaid 解析通过。
