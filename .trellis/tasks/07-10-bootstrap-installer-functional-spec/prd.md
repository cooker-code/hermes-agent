# 重构 Bootstrap Installer 前后端 Spec

## Goal

分别说明 Bootstrap Installer 的 React WebView 与 Tauri/Rust 安装后端，覆盖安装、更新、修复、进程、日志和 fast path。

## Requirements

- 保留 `bootstrap-installer/frontend`，新增 `bootstrap-installer/backend`。
- 前端覆盖 route/store/event reducer；后端覆盖 Tauri command、Rust state、manifest stages、下载、脚本进程、update 与 launcher fast path。
- 配置 React/Rust/script 组件图、事件/类型关系图、安装时序、更新时序和已安装 fast path 时序。
- 补充 `cargo test`、Tauri build 与前端 typecheck 的真实验证规则。

## Acceptance Criteria

- [ ] React 和 Rust 技术栈、owner、错误与日志边界清晰分开。
- [ ] 三条用户路径均有真实方法调用时序和源码证据。
- [ ] 原有遗漏的 Rust 测试与构建验证进入 Spec。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
