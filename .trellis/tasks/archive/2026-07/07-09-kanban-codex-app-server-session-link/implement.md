# 执行计划

## 检查顺序

1. 读取源笔记、Trellis spec、现有 Kanban/Codex runtime 代码和测试。
2. 确认现有测试是否已经覆盖 dispatcher 到 reviewer profile agent adapter 的启动合同。
3. 补充最小测试缺口，优先放在 `tests/hermes_cli/test_kanban_db.py` 或相邻 Kanban agent adapter 测试。
4. 运行相关测试：
   - `scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q`
   - 如触及 runtime：`scripts/run_tests.sh tests/run_agent/test_codex_app_server_integration.py tests/agent/transports/test_codex_app_server_session.py -q`
5. 做本机实机烟测：
   - 确认 `hermes` 命令来源和 reviewer profile。
   - 创建独立 Kanban 测试 task。
   - 触发一次 dispatcher。
   - 核对 reviewer 日志、Kanban runs、Codex session JSONL。
6. 记录证据与未验证项。

## 风险文件

- `hermes_cli/kanban_db.py`
- `hermes_cli/kanban_workers.py`
- `agent/codex_runtime.py`
- `agent/transports/codex_app_server_session.py`
- `tests/hermes_cli/test_kanban_db.py`
- `tests/run_agent/test_codex_app_server_integration.py`

## 本地烟测命令草案

```bash
type -a hermes
hermes profile list
hermes kanban --board codex-appserver-smoke boards create codex-appserver-smoke --switch
hermes kanban create "Smoke: reviewer Codex app-server session" \
  --assignee reviewer \
  --workspace dir:/Users/blank/wangliang/gitcode/hermes-agent \
  --body "只回复一句：smoke ok。不要修改文件。"
hermes kanban dispatch --max-spawn 1
rg -n "codex app-server thread started|work kanban task|<task_id>" \
  ~/.hermes/profiles/reviewer/logs/agent.log* ~/.codex/sessions/2026/07/09/*.jsonl
```

实际命令以 `hermes kanban --help` 当前参数为准；若命令面不同，先从 `hermes_cli/kanban.py` 和 CLI help 修正。
