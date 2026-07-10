# Design

## Scope

本任务只覆盖 Kanban dispatcher 到 agent adapter 的本地契约测试，不做真实模型调用，也不改动运行时配置。

## Evidence

- `t_877585f3` 和 `t_28ebfaa2` 均位于 `/Users/blank/.hermes/kanban/boards/data-analysis-template/kanban.db`，状态为 `done`。
- 本地 `~/.hermes/config.yaml` 中 `kanban.agent_adapters` 已配置 `hermes`、`codex`、`pi`，三者命令在本机都存在且可执行。
- `claude-code` 虽在本机配置为 enabled，但用户明确要求不要测试。

## Test Design

- 路由层测试放在 `tests/hermes_cli/test_kanban_worker_routes.py`，使用临时 profile 和 fake executable 验证 adapter availability 与 lane resolution。
- spawn 层测试放在 `tests/hermes_cli/test_kanban_db.py`，沿用现有 `_default_spawn` / `_spawn_agent_adapter` 的 fake `subprocess.Popen` 模式。
- `codex` / `pi` 用同一参数化测试覆盖外部 adapter 模板展开；参数列表只包含 `codex` 和 `pi`，不包含 `claude-code`。
- 所有测试只检查 argv/env/cwd/log 文件句柄，不启动真实 CLI。
- 部署验证在真实安装目录 `/Users/blank/.hermes/hermes-agent` 上执行：同步最小运行时文件、重启 `ai.hermes.gateway`，再用临时 smoke board 和临时 fake worker 让 gateway 实际 spawn `hermes`、`codex`、`pi` 三条 agent adapter。验证后恢复用户真实配置和真实命令。

## Boundaries

- 不在测试中读取用户真实 API key。
- 不执行 `claude`、`codex exec`、`pi --print` 等模型调用。
- 不把生产 task id 写成单元测试 fixture；生产 task id 只记录在 task 验证文档中，单元测试使用合成 task id。
