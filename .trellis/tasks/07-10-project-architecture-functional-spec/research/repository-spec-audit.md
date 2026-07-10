# 仓库架构与现有 Spec 审计

## 审计口径

- 时间：2026-07-10（北京时间）。
- 基线：当前提交 `2089be4`；工作区存在大量未提交内容，因此结论同时标记了需增量合并的重叠文件。
- 方法：读取 `.trellis/spec/`、`AGENTS.md`、package manifest、代表源码和测试；使用 GitNexus 索引辅助确认依赖中心，再回到源码核验。
- GitNexus：索引成功，覆盖 223,446 nodes、391,386 edges、4,954 clusters、300 flows。全局 registry 有多个仓库，查询必须显式使用 `-r hermes-agent`。
- 边界：本文件是规划证据快照，不是最终架构规范；易漂移的数量和版本不能直接复制为长期契约。

## 总体结论

| 验证项 | 结果 | 证据 | 规划影响 |
|---|---|---|---|
| Spec 规模 | 当前约 59 个 Markdown、2,390 行 | `.trellis/spec/` 文件扫描 | 不能从空模板开始，必须保留已有有效内容后重组 |
| 图表覆盖 | 当前 Spec 中 Mermaid 为 0 | `rg '^```mermaid' .trellis/spec` | 全局与包级都需要补结构、时序、状态和 ER 图 |
| 后端质量 | 有项目事实，但功能域不完整且有事实偏差 | `hermes-python/backend/*` | 重写索引，补 Agent、Provider、Gateway、RPC、Cron、ACP 等 |
| 前端质量 | 多包沿用高度相似的六文件模板 | 各 `*/frontend/` | 按真实进程、传输、状态和功能重组，不再复制通用规则 |
| 共享层 | `apps/shared` 被重复拆成 backend/frontend，但本质是传输契约库 | `apps/shared/src/*` | 合并为 `shared/transport/` |
| 原生层 | Desktop Electron 与 Installer Rust/Tauri 被挤进 frontend | `apps/desktop/electron/`、`apps/bootstrap-installer/src-tauri/` | 两个包都新增 backend 层 |
| Website | Docusaurus 包未进入 Trellis package/spec 导航 | `website/package.json`、`.trellis/config.yaml` | 新增 website package 与 frontend/docs Spec |
| 可持续同步 | Phase 3.3 只有判断，没有路径映射和阻断检查 | `.trellis/workflow.md`、`trellis-check` | 新增 Spec impact 规则、脚本、测试和 CI gate |

## 后端真实功能域

| 功能域 | 设计入口 | 代表验证 |
|---|---|---|
| CLI 与进程路由 | `hermes_cli/main.py::main`、`hermes_cli/subcommands/*`、`cli.py::HermesCLI` | `tests/docker/test_main_invocation.py`、`tests/cli/*` |
| Agent 初始化与循环 | `run_agent.py::AIAgent`、`agent/agent_init.py::init_agent`、`agent/conversation_loop.py::run_conversation` | `tests/run_agent/test_message_sequence_repair.py` |
| Prompt 与缓存 | `agent/system_prompt.py`、`agent/prompt_builder.py`、`agent/prompt_caching.py` | `tests/run_agent/test_anthropic_prompt_cache_policy.py` |
| Provider 与 Transport | `providers/base.py::ProviderProfile`、`agent/transports/base.py::ProviderTransport` | `tests/providers/test_transport_parity.py` |
| Session、Context、Memory | `hermes_state.py::SessionDB`、`agent/context_compressor.py`、`agent/memory_manager.py`、`agent/memory_provider.py` | `tests/test_hermes_state.py`、`tests/agent/test_memory_provider.py` |
| Tool、Toolset、MCP、环境 | `tools/registry.py::ToolRegistry`、`model_tools.py`、`toolsets.py`、`tools/environments/base.py` | `tests/tools/test_mcp_dynamic_discovery.py` |
| Plugin 与 Skill | `hermes_cli/plugins.py::{PluginManifest,PluginManager}`、`agent/skill_commands.py` | `tests/hermes_cli/test_plugins.py` |
| Gateway 与平台 | `gateway/run.py`、`gateway/platforms/base.py::BasePlatformAdapter`、`gateway/platform_registry.py::PlatformRegistry` | `tests/gateway/test_platform_registry.py` |
| Dashboard、TUI RPC、ACP | `hermes_cli/web_server.py`、`hermes_cli/pty_bridge.py`、`tui_gateway/server.py`、`acp_adapter/server.py` | `tests/test_tui_gateway_server.py`、`tests/acp/test_server.py` |
| Cron 与后台任务 | `cron/jobs.py`、`cron/scheduler.py`、`cron/scheduler_provider.py::CronScheduler` | `tests/cron/test_scheduler.py` |
| Goals、Delegation、Kanban | `hermes_cli/goals.py`、`tools/delegate_tool.py`、`hermes_cli/kanban_db.py`、`hermes_cli/kanban_workers.py` | `tests/hermes_cli/test_goals.py`、`tests/hermes_cli/test_kanban_db.py` |
| 自我改进 | `agent/curator.py`、`agent/learning_graph.py`、`agent/insights.py` | `tests/agent/test_curator.py` |
| 配置与持久化 | `hermes_cli/config.py`、`hermes_cli/profiles.py`、`hermes_state.py`、`cron/jobs.py`、`gateway/session.py` | `tests/hermes_cli/test_config.py` |

## 前端、原生与共享包

| 包 | 技术与进程边界 | 必须讲清的真实链路 |
|---|---|---|
| Desktop | Electron Main + sandbox Preload + React Renderer + Python `hermes serve`；React 19、Vite、nanostores、TanStack Query、assistant-ui、xterm | backend 解析、IPC REST、JSON-RPC chat、多 profile backend pool、session/window 生命周期 |
| Bootstrap Installer | React WebView + Tauri/Rust/Tokio/Serde/Reqwest | install/update/repair、manifest stage、脚本进程、日志、已安装 fast path |
| Shared | 纯 TypeScript transport library，无 React/DB | `JsonRpcGatewayClient` request/event/pending/close、WebSocket URL 与 OAuth ticket |
| TUI | Node/React/nanostores + 自研 Ink；spawn Python stdio JSON-RPC 或 attach WebSocket | `GatewayClient` 双 transport、启动缓冲、event→store→UI、prompt/slash |
| Hermes Ink | React Reconciler + Yoga + Screen typed buffers + ANSI/TTY | React tree→layout→screen→diff→terminal，输入/鼠标/selection 反向链路 |
| Web | React/Vite/Router/Tailwind/xterm/Shared transport | REST auth/profile、PTY+sidecar+events 三通道 chat、dashboard plugin runtime |
| Website | Docusaurus + MDX + Mermaid theme | 文档构建、预生成、国际化、图表 lint 与发布边界 |

## 已确认的事实偏差

1. `.trellis/spec/hermes-python/backend/index.md` 自称“Python 初始项目规范、供新项目复制”，不应继续作为 Hermes 权威入口。
2. `COMMAND_REGISTRY` 管理交互式 slash command；正式顶层 CLI 来自 `hermes_cli/main.py` 与 `hermes_cli/subcommands/*`，不能混为同一注册表。
3. `AIAgent` 仍是组合根，但初始化和循环已分别委托给 `agent_init.py`、`conversation_loop.py`。
4. 平台实现不只在 `gateway/platforms/`；大量平台通过 `plugins/platforms/*` 和 deferred `PlatformRegistry` 加载。
5. Dashboard auth audit 写 `$HERMES_HOME/logs/dashboard-auth.log` JSONL，不属于 SQLite owner。
6. `apps/shared` 没有 UI、服务端和数据库；现有 component/hook/database 模板不适用。
7. Dashboard `/chat` 嵌入 TUI PTY，Desktop 是独立 React chat，两者不能合并成一个前端架构。

## 图表规划清单

### 全局

- 系统上下文图：用户入口、运行面、Python core、外部模型/平台/存储。
- 进程/容器图：CLI、Gateway、TUI、Dashboard、Desktop、Installer、Website。
- package 依赖图与前端/后端/共享技术栈图。
- 关键入口到 `AIAgent` 的统一数据流图。

### 后端

- `AIAgent` 组合类图；Provider transport 类图；Plugin/Registry 类图；Gateway adapter 类图；Cron 调度类图。
- Session/Kanban ER 图；配置和文件/数据库数据所有权图。
- CLI chat、Gateway message、Tool call、Cron、Kanban、Dashboard/TUI、ACP 时序图。

### 前端与原生

- Desktop Main/Preload/Renderer/Backend 组件图与启动、prompt、多 profile 时序图。
- Installer React/Rust/script 组件图与安装、更新、fast path 时序图。
- Shared JSON-RPC 类图、连接状态图、OAuth ticket 时序图。
- TUI spawn/attach 组件图、prompt/slash 时序图、event/store/UI 数据流图。
- Ink Reconciler/Yoga/Screen/Terminal 类图、frame render 与输入时序图。
- Web route/plugin 图、REST auth/profile 数据流、PTY 三通道和 plugin loading 时序图。

## GitNexus 使用结论

- `context` 能确认关键静态关系，例如 `JsonRpcGatewayClient` 被 `web::GatewayClient` 和 `desktop::HermesGateway` 继承，适合生成真实类图。
- Broad semantic query 对超大仓库会混入测试和低相关定义，不能把 graph 输出直接当最终权威。
- 所有最终 Spec 结论必须继续回读代表源码和测试；GitNexus 用于发现入口、依赖中心和遗漏，不用于替代源码证据。
