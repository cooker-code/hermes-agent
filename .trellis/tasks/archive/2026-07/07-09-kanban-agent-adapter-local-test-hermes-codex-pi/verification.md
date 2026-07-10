# Verification

> 路由演进说明：本页前半部分保留 2026-07-09 当时的 `lane_config` / `profile_policy` 现场证据；当前 canonical 契约已由 `07-09-kanban-agent-adapter-profile-config-routing` 收敛为 `assignee -> profile -> config.yaml:kanban.agent_adapter`，新代码与回归测试以 `profile_config` 为准。

## 2026-07-09 真实 board / 真实 agent 最终验收

验收口径：不加载 MCP，不启动 `claude-code`；直接使用真实 board `data-analysis-template`，由 gateway 调度真实 Hermes / Codex / Pi agent。每张卡只执行最小只读检查 `pwd`，并由 agent 自己回写 Kanban `complete`。

部署动作：

- 将 repo 中更新后的 `/Users/blank/wangliang/gitcode/hermes-agent/hermes_cli/profiles.py` 部署到实际运行目录 `/Users/blank/.hermes/hermes-agent/hermes_cli/profiles.py`。
- gateway 已重启验证：`28262 -> 89553 -> 94918`，当前运行入口为 `/Users/blank/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace`。
- 保留 profile agent adapter policy：`code-engineer -> hermes`、`frontend -> pi`、`backend -> codex`。
- 新增 lane `reviewer-codex-server`：使用 profile `reviewer`，agent adapter `hermes`，用于验证 reviewer profile 的 `openai_runtime=codex_app_server` 仍可用。

真实 Kanban 任务结果：

| Task | Kanban assignee | 实际 profile | 实际 agent adapter | Route source | Run | 状态 | Agent session / thread | 会话或证据文件 |
|---|---|---|---|---|---:|---|---|---|
| `t_ad6d0691` | `code-engineer` | `code-engineer` | `hermes / hermes` | `legacy_hermes_profile` | 28 | `done` / `completed` | Hermes `20260709_185353_c6d8ed` | `/Users/blank/.hermes/profiles/code-engineer/state.db`; log `/Users/blank/.hermes/kanban/boards/data-analysis-template/logs/t_ad6d0691.log` |
| `t_25105b51` | `reviewer-codex-server` | `reviewer` | `hermes / hermes`; runtime `codex_app_server` | `lane_config` | 29 | `done` / `completed` | Hermes `20260709_185353_cb52d7`; app-server thread `019f4683` | `/Users/blank/.hermes/profiles/reviewer/state.db`; app-server evidence `/Users/blank/.hermes/profiles/reviewer/logs/agent.log`; task log `/Users/blank/.hermes/kanban/boards/data-analysis-template/logs/t_25105b51.log` |
| `t_4117bbec` | `frontend` | `frontend` | `pi / pi` | `profile_policy` | 32 | `done` / `completed` | Pi `019f4684-be34-728b-895e-351237bcff30` (`kanban-t_4117bbec`) | `/Users/blank/.pi/agent/sessions/--Users-blank-wangliang-gitcode-data-analysis-template--/2026-07-09T10-55-32-404Z_019f4684-be34-728b-895e-351237bcff30.jsonl`; log `/Users/blank/.hermes/kanban/boards/data-analysis-template/logs/t_4117bbec.pi.log` |
| `t_2876bb76` | `backend` | `backend` | `codex / codex` | `profile_policy` | 33 | `done` / `completed` | Codex `019f4684-bcb3-78b1-b5d2-c92008e05e86` | `/Users/blank/.codex/sessions/2026/07/09/rollout-2026-07-09T18-55-32-019f4684-bcb3-78b1-b5d2-c92008e05e86.jsonl`; log `/Users/blank/.hermes/kanban/boards/data-analysis-template/logs/t_2876bb76.codex.log` |

回写结果均为：

| Task | Result |
|---|---|
| `t_ad6d0691` | `AGENT_ROUTE_OK profile=code-engineer agent_adapter=hermes cwd=/Users/blank/wangliang/gitcode/data-analysis-template` |
| `t_25105b51` | `AGENT_ROUTE_OK profile=reviewer agent_adapter=hermes cwd=/Users/blank/wangliang/gitcode/data-analysis-template` |
| `t_4117bbec` | `AGENT_ROUTE_OK profile=frontend agent_adapter=pi cwd=/Users/blank/wangliang/gitcode/data-analysis-template` |
| `t_2876bb76` | `AGENT_ROUTE_OK profile=backend agent_adapter=codex cwd=/Users/blank/wangliang/gitcode/data-analysis-template` |

补充说明：

- 第一次 `frontend/backend` 调度失败是因为实际安装目录的 `profiles.py` 仍是旧版本，未读取 `agent_adapter_policy`，导致二者被错误按 Hermes profile 启动。部署 `profiles.py` 并重启 gateway 后，重新 unblock + dispatch，第二次 run 使用 `profile_policy` 正确路由到 `pi` 和 `codex`。
- `backend/Codex` 完成卡片后子进程短时间未退出，已在确认 run `33` 为 `completed` 后终止空挂进程；Kanban 记录未受影响。

## 本地真实配置

- `t_877585f3`：`data-analysis-template` board，assignee=`data-engineer`，状态 `done`，run outcome=`completed`。
- `t_28ebfaa2`：`data-analysis-template` board，assignee=`reviewer`，状态 `done`，run outcome=`completed`。
- 本机真实命令可启动：
  - `hermes --version` -> `Hermes Agent v0.18.2`
  - `codex --version` -> `codex-cli 0.142.5`
  - `pi --version` -> `0.80.3`
- Pi 本机配置：`/Users/blank/.pi/agent/settings.json` 中 `defaultProvider=openai-codex`，`defaultModel=gpt-5.5`。
- 当前真实配置恢复后：
  - `hermes` command=`/Users/blank/.local/bin/hermes`
  - `codex` command=`/Applications/Codex.app/Contents/Resources/codex`
  - `pi` command=`/Users/blank/.npm-global/bin/pi`
  - `claude-code` 未纳入 smoke 或 pytest 目标。

## 部署与服务重启

- 实际服务入口：`/Users/blank/.local/bin/hermes` -> `/Users/blank/.hermes/hermes-agent/venv/bin/hermes`。
- 部署文件：
  - `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_db.py`
  - `/Users/blank/.hermes/hermes-agent/hermes_cli/kanban_workers.py`
- 部署备份目录：`/Users/blank/.hermes/hermes-agent/.codex-deploy-backups/20260709_183013-kanban-agent-adapter-routes`
- gateway 重启：
  - 初次部署后：PID `84109` -> `24463`
  - smoke 恢复后最终：PID `28262`
- gateway 日志证据：
  - `2026-07-09 18:33:32` dispatcher embedded with `interval=5.0s`
  - `2026-07-09 18:33:33` `kanban dispatcher [worker-smoke-20260709_183319]: spawned=3`
  - 恢复后 `2026-07-09 18:33:47` dispatcher embedded with `interval=60.0s`

## 服务级 smoke

临时 smoke board：`worker-smoke-20260709_183319`。验证后已删除。

| Task | Assignee | Status | Result |
|---|---|---|---|
| `t_f112ed1e` | `smoke-codex` | `done` | `gateway smoke completed adapter=codex` |
| `t_f63d418c` | `smoke-hermes` | `done` | `gateway smoke completed adapter=hermes` |
| `t_e7884324` | `smoke-pi` | `done` | `gateway smoke completed adapter=pi` |

`task_runs` 路由记录：

| Task | Profile | Worker | Adapter | Outcome |
|---|---|---|---|---|
| `t_f63d418c` | `default` | `hermes` | `hermes` | `completed` |
| `t_f112ed1e` | `default` | `codex` | `codex` | `completed` |
| `t_e7884324` | `default` | `pi` | `pi` | `completed` |

说明：为了验证部署后的 gateway spawn 链路且不消耗模型额度，smoke 期间临时把 `codex`/`pi` command 和 `HERMES_BIN` 指到本地 smoke worker；该 worker 只回写 Kanban complete。验证后已恢复真实配置并清除 launchd 临时环境变量。

## Pytest

- `scripts/run_tests.sh tests/hermes_cli/test_kanban_worker_routes.py -q`
  - 结果：8 passed
- `scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q -k "adapter or reviewer_profile"`
  - 结果：4 passed
