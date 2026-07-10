# Fix Kanban agent adapters endpoint 404

## Goal

恢复当前 `http://127.0.0.1:9119/kanban` 的 Orchestration settings，使前端请求
`GET /api/plugins/kanban/agent-adapters` 时不再返回 404，并确保页面能够加载
Agent adapters 配置。

## Confirmed Facts

- 当前 9119 dashboard 进程启动于 2026-07-09 21:07:47（北京时间）。
- 已部署的 `plugin_api.py`、`dist/index.js`、`kanban_workers.py` 都晚于进程启动，
  且与当前仓库文件 SHA-256 完全一致。
- 磁盘上的 `plugin_api.py` 已注册 `GET/PUT /agent-adapters`，同时保留
  `GET/PUT /worker-adapters` 兼容路由。
- 当前运行态仍表现为旧版本：`GET /agent-adapters` 返回 404，
  `GET /worker-adapters` 返回 200，`/profiles` 仍返回旧 `worker_policy` 结构。
- 因此根因是 dashboard 在部署新文件后未重启，Python 进程仍持有旧模块和路由表；
  不是当前仓库缺少 API 实现。

## Requirements

- 只重启当前 9119 dashboard 进程，使用相同 host、port 和 `--no-open` 参数。
- 不修改 Kanban 数据库、用户配置或 Gateway 进程。
- 重启后对新旧两个 endpoint 做带 dashboard session token 的真实 HTTP 验证。
- 验证 Kanban 页面不再显示 `No such API endpoint: /api/plugins/kanban/agent-adapters`。

## Acceptance Criteria

- [x] 9119 端口由新的 dashboard 进程监听，且进程启动时间晚于部署文件时间。
- [x] `GET /api/plugins/kanban/agent-adapters` 返回 200，并包含 `agent_adapters`。
- [x] 兼容接口 `GET /api/plugins/kanban/worker-adapters` 仍返回 200。
- [x] `/kanban` 的 Orchestration settings 可加载，不再出现截图中的 404 错误。

## Out of Scope

- 不重复实现已经存在的 `/agent-adapters` 路由。
- 不改 adapter 配置、lane 配置、profile 配置或任务状态。
- 不重启 Hermes Gateway，不执行真实 worker dispatch。

## Notes

- 这是运行态热更新失配的轻量修复，PRD-only 足够。
