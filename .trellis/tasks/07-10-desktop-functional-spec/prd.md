# 重构 Desktop 前后端 Spec

## Goal

分别说明 Electron Desktop 的 Renderer 前端与 Electron Main/Preload/本地后端编排层，使启动、连接、聊天、状态和安全边界可通过图快速理解。

## Requirements

- 保留 `hermes/frontend`，新增 `hermes/backend`，明确 Main、Preload、Renderer、Python `hermes serve` 四层。
- 覆盖 local/remote backend resolution、IPC REST、JSON-RPC chat、多 profile backend pool、session/window、nanostores、TanStack Query、assistant-ui 与 xterm。
- 配置进程组件图、`JsonRpcGatewayClient <- HermesGateway` 类图、启动时序、prompt streaming 时序和多 profile 时序。
- 记录安全边界、fallback、旧 runtime `dashboard --no-open` 兼容和代表测试。

## Acceptance Criteria

- [ ] 前后端 index 和技术栈独立，Electron backend 不再被当作普通 React 前端。
- [ ] REST 与 WebSocket 两条链路、Main/Preload 安全边界和 backend lifecycle 有源码级图表。
- [ ] Desktop 与 Dashboard/TUI 聊天表面的职责没有混写。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
