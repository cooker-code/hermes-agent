# 测试与质量门禁

## 标准测试命令

始终优先使用：

```bash
scripts/run_tests.sh
```

单文件或目录也走 wrapper：

```bash
scripts/run_tests.sh tests/tools/test_kanban_tools.py
scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q
```

不要裸跑 `pytest` 后说等价。wrapper 负责：

- per-file Python subprocess isolation
- 清空凭据类 env vars
- `HERMES_HOME` 指向每个测试的临时目录
- `TZ=UTC`、`LANG=C.UTF-8`、`PYTHONHASHSEED=0`
- 正确选择 `.venv` / `venv` / `~/.hermes/hermes-agent/venv`

参考：`scripts/run_tests.sh`、`scripts/run_tests_parallel.py`、`tests/conftest.py`。

## 测试隔离

测试不得依赖开发者真实 `~/.hermes`、真实 API key、真实 gateway session。

- 用 `get_hermes_home()`，不要直接 `Path.home() / ".hermes"`。
- 单测里显式 set env，结束交给 pytest fixture 清理。
- 测试文件之间不能共享 module-level state；如果需要重置，说明状态 owner 有问题。
- 外部服务测试标 `integration`，默认 CI 不跑。

## Ruff 与 typecheck

当前 Python ruff 只强制 `PLW1514`。这不是“没有规范”，而是当前项目选择先守住跨平台编码底线。

- 新文件读写文本必须显式 `encoding="utf-8"`。
- `tests/**`、`skills/**`、`optional-skills/**`、`plugins/**` 有 per-file ignore，不能把这个扩散到核心代码。
- `ty` 配置目标 Python 3.13，规则在 `pyproject.toml`。

## 测试写法

- 行为契约优先，不写变化检测测试。
- 对 config/default/model catalog 这类会变化的数据，测试关系和不变量，不测试固定数量或固定版本字面量。
- 对 bug fix，要先能指出当前 main 上的触发行和修复改变了哪条行为路径。
- 涉及 config propagation、security boundary、remote backend、file/network I/O 的改动要走真实路径，不只 mock。

参考：`AGENTS.md` 的 review rubric、`tests/test_project_metadata.py`、`tests/tools/*`。

## 推荐验证组合

| 改动类型 | 最小验证 |
|---|---|
| Python core/tool | `scripts/run_tests.sh tests/tools/<file>.py` + 相关 `tests/run_agent/` |
| CLI/config | `scripts/run_tests.sh tests/hermes_cli/<file>.py tests/test_cli_*` |
| Gateway/platform | `scripts/run_tests.sh tests/gateway/` + platform-specific tests |
| Kanban | `scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py tests/tools/test_kanban_tools.py` |
| Packaging | `scripts/run_tests.sh tests/test_packaging_metadata.py tests/test_project_metadata.py` |
| Dashboard API | plugin/backend test + frontend build/typecheck as applicable |
