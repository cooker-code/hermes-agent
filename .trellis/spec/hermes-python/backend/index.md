# Hermes Python 后端规范

本目录是 Hermes Agent 的 Python 初始项目规范。后续新建 Python 项目时，可以把这里作为第一版 Trellis spec，再按目标项目删改。

## 适用范围

- 根目录 Python 入口：`run_agent.py`、`cli.py`、`model_tools.py`、`toolsets.py`
- Python 包：`agent/`、`tools/`、`hermes_cli/`、`gateway/`、`cron/`、`tui_gateway/`、`acp_adapter/`、`plugins/`
- 打包与依赖：`pyproject.toml`、`uv.lock`、`MANIFEST.in`
- 测试：`tests/`、`scripts/run_tests.sh`、`scripts/run_tests_parallel.py`

## 开发前检查

1. 先确认改动属于哪个运行面：agent loop、CLI、gateway、dashboard API、TUI gateway、tool、plugin、Kanban、cron 或 packaging。
2. 读本目录中对应文件，不要只读 `index.md`。
3. 搜索现有实现和测试，优先扩展已有注册表、配置入口、生命周期钩子或 helper。
4. 高风险路径必须加真实路径测试：配置传播、SQLite 状态、文件/网络 I/O、权限边界、工具 schema、跨进程 worker。
5. 运行验证优先用 `scripts/run_tests.sh`，不要裸跑 `pytest` 后宣称等价。

## 规范索引

| 文件 | 内容 |
|---|---|
| [technical-framework](./technical-framework.md) | Python 技术栈、依赖策略、运行面总览 |
| [architecture-and-boundaries](./architecture-and-boundaries.md) | agent/CLI/gateway/tool/plugin 边界 |
| [configuration-packaging](./configuration-packaging.md) | config、env、打包、数据文件、uv 规则 |
| [tools-plugins-and-skills](./tools-plugins-and-skills.md) | 工具注册、toolset、plugin、skill 决策 |
| [data-storage-and-kanban](./data-storage-and-kanban.md) | SQLite、session、Kanban、worker 生命周期 |
| [profile-agent-adapter-policy](./profile-agent-adapter-policy.md) | profile agent adapter policy 元数据边界 |
| [codex-app-server-runtime](./codex-app-server-runtime.md) | Codex App-Server 二进制配置与运行时传递契约 |
| [testing-quality](./testing-quality.md) | 测试隔离、lint/typecheck、质量门禁 |

## 技术框架速览

- Python：`>=3.11,<3.14`，由 `pyproject.toml` 明确限制。
- 包管理：`uv` + `setuptools` build backend；核心依赖精确 pin，provider/平台依赖放 extras 或 lazy deps。
- Web/API：FastAPI + Uvicorn 用于 dashboard / serve / plugin API。
- 状态：SQLite 是 session、projects、Kanban 等本地持久层的主力。
- CLI：`hermes_cli.main`、`cli.py`、`hermes_cli/commands.py` 共同承载命令和交互式会话。
- Agent loop：`run_agent.py::AIAgent` 负责对话循环、工具调用、预算和会话持久化。
- 工具：`tools/registry.py` 是工具注册单点，工具文件自注册。
- 网关：`gateway/run.py` 与 `gateway/platforms/` 负责 Telegram/Discord/Slack/WhatsApp 等平台。
- 测试：`scripts/run_tests.sh` 封装 hermetic env 和 per-file subprocess isolation。
