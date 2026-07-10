# 架构边界

## 窄腰原则

Hermes 的核心窄腰是 agent loop + 工具 schema。每新增一个 core tool 都会被发到每次模型调用，因此默认不要加 core tool。

新增能力优先级：

1. 扩展已有实现。
2. CLI 命令 + skill。
3. service-gated tool，使用 `check_fn` 控制可见性。
4. plugin。
5. MCP server catalog。
6. core tool，最后选择。

参考：`AGENTS.md` 的 Footprint Ladder、`tools/registry.py`、`hermes_cli/plugins.py`。

## Agent loop

`run_agent.py::AIAgent` 是同步对话循环的主入口。改动时关注：

- message role alternation 不能被破坏。
- prompt caching 依赖稳定的系统前缀和工具 schema。
- 工具调用预算、grace call、interrupt state 不能局部修补后让 sibling path 漏掉。
- 对话历史、reasoning、tool result message 的结构必须保持 provider adapter 可消费。

相关文件：`run_agent.py`、`agent/chat_completion_helpers.py`、`model_tools.py`。

## CLI 命令

斜杠命令和 CLI 子命令要走注册表，不要新增孤立 if-else。

- 斜杠命令定义在 `hermes_cli/commands.py::COMMAND_REGISTRY`。
- 交互式 CLI dispatch 在 `cli.py::HermesCLI.process_command`。
- gateway/help/Telegram/Slack/autocomplete 都从同一注册表派生。
- 持久设置写入用 `save_config_value()` 或现有 config helper。

新增命令时必须同步 CLI、gateway 可用性、help、autocomplete 和测试。

## Gateway 与平台适配

Gateway 是长期在线的消息与调度层，不是模型 provider 代理。

- `gateway/run.py` 负责事件路由、session、平台命令。
- `gateway/platforms/` 只放平台差异，例如 Telegram、Discord、Slack、WhatsApp、Email、WeCom。
- 平台 adapter 不应私自改 agent core、工具 schema 或 config 文件格式。
- 长期后台行为要有日志、超时、shutdown drain 和可恢复状态。

参考：`gateway/run.py`、`gateway/session.py`、`gateway/platforms/*`。

## Dashboard 与桌面

Dashboard 和桌面是不同表面：

- Dashboard `/chat` 嵌入真实 `hermes --tui`，不要用 React 重写主聊天 transcript/composer。
- Desktop 是 Electron + React + nanostores + JSON-RPC，有自己的 transcript/composer。
- Desktop 后端优先 `hermes serve`，旧 runtime 才 fallback 到 `dashboard --no-open`。
- 共享 WebSocket/JSON-RPC transport 在 `apps/shared`。

参考：`AGENTS.md` 的 TUI/Desktop 章节、`hermes_cli/pty_bridge.py`、`apps/desktop/electron/*`。

## Plugins 与 skills

Plugins 扩展代码能力，skills 扩展 agent 工作流。不要混用：

- skill：说明书 + shell/API 调用，适合外部 CLI/API 工作流。
- plugin：注册工具、hooks、provider、dashboard surface。
- 第三方产品集成默认独立 plugin repo，不进核心 `plugins/`。

参考：`hermes_cli/plugins.py`、`skills/`、`optional-skills/`、`plugins/*/plugin.yaml`。
