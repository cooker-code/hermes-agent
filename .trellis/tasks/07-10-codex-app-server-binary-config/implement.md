# 支持配置 Codex app-server 二进制：实施计划

1. 在 runtime switch 增加 `get_configured_codex_bin()`，把配置路径传给 binary check。
2. 在 `init_agent()` 读取并规范化 `model.codex_bin`。
3. 在 `run_codex_app_server_turn()` 把 agent 配置传给 `CodexAppServerSession`。
4. 增加 runtime status 与 app-server integration 回归测试。
5. 更新后端 Code-Spec，运行目标测试、Python 编译和 diff 检查。

验证命令：

```bash
scripts/run_tests.sh \
  tests/hermes_cli/test_codex_runtime_switch.py \
  tests/run_agent/test_codex_app_server_integration.py \
  tests/agent/transports/test_codex_app_server_session.py -q

python3 -m py_compile \
  agent/agent_init.py \
  agent/codex_runtime.py \
  hermes_cli/codex_runtime_switch.py
```
