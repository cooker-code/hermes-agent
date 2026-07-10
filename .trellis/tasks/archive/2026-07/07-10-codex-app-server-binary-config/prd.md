# 支持配置 Codex app-server 二进制

## Goal

允许 profile 在 `config.yaml` 通过 `model.codex_bin` 指定 Codex CLI 的绝对路径，使 runtime 状态检查和真实 `CodexAppServerSession` 使用同一个二进制，而不要求桌面 App 内置 CLI 必须出现在 shell `PATH`。

## Requirements

- `model.codex_bin` 是可选非秘密配置；空值等价于未配置。
- 未配置时继续使用命令名 `codex`，保持当前兼容行为。
- `hermes_cli.codex_runtime_switch.apply()` 的 binary/version 检查必须使用配置路径，并在状态消息中展示所检查的路径。
- `agent.agent_init.init_agent()` 必须把配置路径传入 agent；`run_codex_app_server_turn()` 必须传给 `CodexAppServerSession(codex_bin=...)`。
- 配置路径不可用时返回现有可诊断错误，不静默改用另一个二进制。
- 不改变 `openai_runtime` 选择、provider、API credential 或 Codex thread 复用语义。

## Acceptance Criteria

- [x] 未配置 `model.codex_bin` 时 binary check 和 session 都使用 `codex`。
- [x] 配置绝对路径时，runtime status binary check 收到该路径并在消息中展示。
- [x] `init_agent()` 规范化非空值并保存到 `agent.codex_bin`。
- [x] `run_codex_app_server_turn()` 把 `agent.codex_bin` 传给 `CodexAppServerSession`。
- [x] runtime switch、app-server integration 和 transport 回归测试通过。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
