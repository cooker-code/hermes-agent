# 技术设计

## 链路边界

目标链路分两段验证：

1. Kanban dispatcher 段：`ready` task 经过 `kanban_workers.resolve_worker_route()` 解析到 `profile=reviewer`、`agent_adapter=hermes`、`adapter=hermes`，随后 `kanban_db._default_spawn()` 启动 `hermes -p reviewer --accept-hooks chat -q "work kanban task <id>"`，并注入 board、workspace、task、run、claim lock 等环境变量。
2. reviewer runtime 段：reviewer profile 的 Hermes worker 读取 profile 配置，`AIAgent` 进入 `api_mode == "codex_app_server"`，由 `agent.codex_runtime.run_codex_app_server_turn()` 创建 `CodexAppServerSession`，调用 Codex app-server `thread/start`，日志出现 `agent.transports.codex_app_server_session: codex app-server thread started: id=<short> profile=<permission> cwd=<workspace>`，Codex 侧 JSONL session 落到 `~/.codex/sessions/YYYY/MM/DD/rollout-...<session_id>.jsonl`。

这不是外部 `codex` agent adapter 路径。外部 adapter 是另一个能力面，需要 `kanban.agent_adapters.codex.argv_template`，不作为本任务主验收。

## 本地验证策略

自动化测试验证 dispatcher 合同，不启动真实模型：

- 构造临时 `HERMES_HOME` 和 reviewer profile。
- 创建 ready Kanban task，运行 `dispatch_once()`。
- 用 stub spawn 或 patch `subprocess.Popen` 捕获命令、cwd 和环境变量。
- 断言 prompt、profile、workspace、board、`HERMES_KANBAN_TASK`、`HERMES_KANBAN_RUN_ID` 等关键字段。

实机烟测验证 runtime 落盘：

- 先确认 reviewer profile 存在且配置可触发 `codex_app_server`。
- 在独立测试 board 或可清理 task 上创建低风险任务，workspace 指向当前 repo 或临时目录。
- 手动运行一次 `hermes kanban dispatch --max-spawn 1`，等待 worker 完成或至少进入 Codex app-server。
- 查 reviewer 日志、Kanban runs、Codex session JSONL，按源笔记的证据链绑定 task id。

## 兼容与风险

- 不依赖真实 `~/.hermes` 的测试必须走临时 home，避免污染用户真实 Kanban board。
- 实机烟测会使用本机真实 Hermes/Codex 登录和模型额度；任务内容必须低风险、短文本、只读。
- 如果本机没有项目 venv，测试命令必须使用 `scripts/run_tests.sh` 的回退路径。
- 不新增 core tool；如需长期复用，优先考虑 CLI 诊断或 skill 文档，而不是扩大模型工具 schema。

## 回滚

- 自动化测试改动可单文件回滚。
- 实机烟测产生的 Kanban 测试 card、worker log 和 Codex session 文件只作为本地证据，不写入产品状态。
