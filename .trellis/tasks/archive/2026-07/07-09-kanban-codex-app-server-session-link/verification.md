# 验证记录

## 自动化测试

已新增测试：

- `tests/hermes_cli/test_kanban_db.py::TestSharedBoardPaths::test_dispatcher_spawn_launches_reviewer_profile_with_kanban_task_prompt`

验证点：

- dispatcher 启动 `hermes -p reviewer --accept-hooks chat -q "work kanban task <id>"`。
- worker cwd 为 Kanban workspace。
- 注入 `HERMES_HOME=<root>/profiles/reviewer`、`HERMES_PROFILE=reviewer`。
- 注入 `HERMES_KANBAN_TASK`、`HERMES_KANBAN_RUN_ID`、`HERMES_KANBAN_CLAIM_LOCK`、`HERMES_KANBAN_BOARD`、`HERMES_KANBAN_DB`、`HERMES_KANBAN_WORKSPACES_ROOT`、`TERMINAL_CWD`。

运行结果：

```text
scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q -k reviewer_profile_with_kanban_task_prompt
=> 1 passed

scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q
=> 227 passed

scripts/run_tests.sh tests/run_agent/test_codex_app_server_integration.py tests/agent/transports/test_codex_app_server_session.py -q
=> 93 passed
```

## 历史实机链路复核

复核源笔记中的真实本机 run：

- Kanban board: `data-analysis-template`
- Kanban task: `t_28ebfaa2`
- Kanban run: `27`
- Hermes session: `20260709_170900_eeaaff`
- Codex session: `019f4623-40e7-76a0-84f3-f06b1de82672`
- Codex session file: `/Users/blank/.codex/sessions/2026/07/09/rollout-2026-07-09T17-09-03-019f4623-40e7-76a0-84f3-f06b1de82672.jsonl`

证据：

```text
hermes kanban --board data-analysis-template runs t_28ebfaa2 --json
=> run #27, profile=reviewer, outcome=completed

rg reviewer log
=> 2026-07-09 17:09:02 conversation turn msg='work kanban task t_28ebfaa2'
=> 2026-07-09 17:09:04 codex app-server thread started: id=019f4623 profile=workspace-write cwd=/Users/blank/wangliang/gitcode/data-analysis-template

jq session_meta
=> session_id=019f4623-40e7-76a0-84f3-f06b1de82672
=> cwd=/Users/blank/wangliang/gitcode/data-analysis-template
=> originator=hermes
=> source=vscode
=> model_provider=openai

jq event_msg
=> work kanban task t_28ebfaa2
```

## 新临时 home 烟测

尝试用 `.trellis/.runtime/codex-appserver-smoke-home` 跑隔离 smoke：

- task: `t_7dc18386`
- dispatcher: 成功 spawn reviewer worker
- run #1: crashed，worker log 显示 `No Codex credentials stored. Run hermes auth to authenticate.`
- run #2: 手动 block 为 `capability`，原因是临时 `HERMES_HOME` 没有 Hermes openai-codex 凭据。

结论：

- 隔离 smoke 证明 dispatcher 到 profile agent adapter 的本机进程启动成立。
- 隔离 smoke 未进入 Codex app-server runtime，原因是 Hermes openai-codex 凭据绑定在真实 profile home，不在临时 home。
- 本次实机 runtime 证据采用源笔记中的真实 reviewer profile run 复核。

## 当前配置注意点

当前真实 `~/.hermes/profiles/reviewer/profile.yaml` 中 `agent_adapter_policy.primary_agent_adapter=codex`，真实 root config 也启用了 `kanban.agent_adapters.codex`。因此如果今天重新创建 `assignee=reviewer` 的 Kanban task 并直接让 dispatcher 跑，可能会走外部 `codex exec` adapter，而不是源笔记中的 Hermes profile agent adapter -> Codex app-server 链路。

要复现源笔记链路，测试环境需要显式保证 route 为 `agent_adapter=hermes, profile=reviewer`，或者直接使用没有 `agent_adapter_policy.primary_agent_adapter=codex` 的临时 reviewer profile。
