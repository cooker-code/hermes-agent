# Verification

时间：2026-07-10 09:45-09:48（北京时间）

## Root Cause

- 旧 Dashboard PID `33423` 启动于 2026-07-09 21:07:47。
- 已部署的 `plugin_api.py`、`dist/index.js`、`kanban_workers.py` 修改时间均晚于旧进程。
- 磁盘代码已注册 `/agent-adapters`，但旧运行态仍只响应 `/worker-adapters`。
- 结论：部署文件后未重启 Dashboard，导致前端 bundle 与进程内 API 路由表版本错位。

## Runtime Fix

- 停止旧 PID `33423`；因 OTLP exporter shutdown 超时，优雅停止后清理残留进程。
- 通过 launchd 临时 job `ai.hermes.dashboard.9119` 启动同参数 Dashboard：
  `dashboard --no-open --host 127.0.0.1 --port 9119`。
- 新 PID：`95884`，启动时间 2026-07-10 09:45:26。
- 未重启 Gateway，未发送配置写请求，未执行 worker dispatch。

## API Verification

使用 `/kanban` HTML 注入的 dashboard session token 做真实 HTTP 请求：

| Endpoint | Result | Response contract |
| --- | --- | --- |
| `GET /api/plugins/kanban/agent-adapters` | 200 | `agent_adapters`，4 项 |
| `GET /api/plugins/kanban/worker-adapters` | 200 | `agent_adapters` + `worker_adapters`，4 项 |
| `GET /api/plugins/kanban/profiles` | 200 | `profiles`，8 项 |
| `GET /api/plugins/kanban/orchestration` | 200 | orchestration 配置字段完整 |

## Browser Verification

- URL：`http://127.0.0.1:9119/kanban`
- 页面标题：`Hermes Agent - Dashboard`
- 刷新后 Kanban board 正常渲染，不是空白页，无框架错误遮罩。
- 展开 `Orchestration settings` 后：
  - `Save agent adapters` 按钮存在且可见；
  - `No such API endpoint: /api/plugins/kanban/agent-adapters` 命中数为 0；
  - `Failed to load: 404` 命中数为 0。
- Console 无 error；仅有一条 `task queue exceeded allotted deadline by 32ms` warn，未影响功能。
- 截图：`/tmp/kanban-agent-adapters-fixed-final.png`。

## Regression Test

```text
scripts/run_tests.sh tests/plugins/test_kanban_dashboard_plugin.py -q -k 'agent_adapters'
5 passed, 0 failed
```
