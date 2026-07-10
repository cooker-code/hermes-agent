# 建立 Bootstrap Installer 前后端功能 Spec

## Goal

按安装、更新、修复和已安装 fast path 说明 React WebView、Tauri command、Rust state、manifest stage、下载/脚本进程与 launcher。

## Deliverables

- `.trellis/spec/features/bootstrap-installer/index.md`
- `.trellis/spec/features/bootstrap-installer/frontend.md`
- `.trellis/spec/features/bootstrap-installer/backend.md`
- `.trellis/spec/features/bootstrap-installer/flows.md`

## Acceptance Criteria

- [ ] React 与 Rust/Tauri/script owner、状态、事件、错误和日志边界分开。
- [ ] install/update/repair/fast-path 使用真实方法和时序图。
- [ ] manifest、下载、子进程、回滚和平台差异有源码证据。
- [ ] typecheck、前端测试、`cargo test`/build 验证规则明确。
