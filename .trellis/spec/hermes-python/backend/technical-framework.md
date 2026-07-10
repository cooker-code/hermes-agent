# Python 技术框架

## Python 与依赖管理

`pyproject.toml` 是 Python 技术栈的权威入口。

- `requires-python = ">=3.11,<3.14"` 是有意限制。不要随手放宽到 3.14；当前注释说明了 Rust-backed transitive wheels 尚未覆盖 3.14 时会触发源码构建失败。
- 构建系统使用 `setuptools>=77.0,<83`，因为 PEP 639 的 `license = "MIT"` 依赖新版 setuptools。
- 核心依赖尽量 exact pin，例如 `openai==2.24.0`、`pydantic==2.13.4`、`requests==2.33.0`。新增核心依赖必须解释为什么每个 Hermes session 都需要。
- 可选 provider、平台、TTS/STT、cloud backend 等放在 `[project.optional-dependencies]`，并优先走 `tools/lazy_deps.py` 的首次使用安装路径。
- 修改依赖后必须更新 `uv.lock`，不要只改 `pyproject.toml`。

参考：`pyproject.toml` 的 Core 依赖注释、`[all]` extra 注释、`tools/lazy_deps.py`。

## 运行面

| 运行面 | 入口 | 本地规则 |
|---|---|---|
| Agent loop | `run_agent.py::AIAgent` | 保持 system prompt 和 tool schema 稳定，避免中途换工具集破坏缓存 |
| 交互 CLI | `cli.py::HermesCLI`、`hermes_cli/main.py` | 斜杠命令走 `hermes_cli/commands.py` 注册表，不散落新命令 |
| Tools | `tools/registry.py`、`model_tools.py` | 工具文件自注册；新能力先问是否应该是 skill/plugin/CLI |
| Gateway | `gateway/run.py`、`gateway/platforms/` | 平台适配器接入同一个 agent core，平台差异留在 adapter 层 |
| Dashboard/serve | `hermes_cli/web_server.py`、plugin dashboard API | FastAPI endpoint 要保留 profile/config/security 边界 |
| TUI gateway | `tui_gateway/server.py` | JSON-RPC 后端拥有模型调用与 session；Ink 只渲染和发请求 |
| Cron | `cron/`、`hermes_cli/cron.py` | 定时任务是长期后台职责，日志、超时、delivery 要可诊断 |
| Kanban | `hermes_cli/kanban_db.py`、`tools/kanban_tools.py` | SQLite board + worker lifecycle 是统一契约 |

## Web/API 技术栈

FastAPI/Starlette/Uvicorn 用于 dashboard 与 headless serve。新增 API 时：

- schema 必须向后兼容；新增字段优先 additive，不改已有字段类型。
- 对 profile-scoped 数据要显式传 profile 或使用已有 profile resolution helper。
- 上传文件必须依赖 `python-multipart`，该依赖已在 core/web extra 中声明。
- 对认证、OAuth、dashboard session、WebSocket ticket 等逻辑，优先复用 `hermes_cli/dashboard_auth/`。

参考：`hermes_cli/web_server.py`、`hermes_cli/dashboard_auth/*`、`plugins/kanban/dashboard/plugin_api.py`。

## SQLite 与本地状态

Hermes 是本地优先产品，SQLite 是主持久层：

- session：`hermes_state.py::SessionDB`
- Kanban：`hermes_cli/kanban_db.py`
- projects：`hermes_cli/projects_db.py`
- dashboard auth/audit：`hermes_cli/dashboard_auth/`

写入路径要用 `hermes_constants.get_hermes_home()` 或对应 profile-aware helper，不要直接拼 `Path.home() / ".hermes"`，测试隔离会抓这类错误。

## Windows 与跨平台

跨平台不是附加项。新增文件、进程、PTY、路径、日志逻辑时必须考虑 Windows：

- 文本文件读写显式 `encoding="utf-8"`，Ruff 只启用 `PLW1514` 就是为了防止 locale 编码腐蚀。
- 进程检查优先 `psutil`，不要用 POSIX-only 的 `os.kill(pid, 0)` 当跨平台方案。
- PTY 分支由 `ptyprocess` / `pywinpty` marker 管理。
- Windows 日志轮转有 `concurrent-log-handler`，不要重新发明跨进程 rename。

参考：`pyproject.toml`、`hermes_logging.py`、`tests/tools/test_windows_compat.py`。
