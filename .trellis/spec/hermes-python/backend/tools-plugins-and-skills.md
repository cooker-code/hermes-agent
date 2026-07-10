# Tools、Plugins 与 Skills

## Tool 注册

Python tool 必须通过 `tools/registry.py` 自注册。

本地模式：

1. 在 `tools/<name>.py` 定义 schema、handler、availability check。
2. 顶层调用 `registry.register(...)`。
3. `model_tools.py` 触发 discovery。
4. 工具 availability 用 `check_fn`，不要在调用时才暴露“工具不存在”。

`check_fn` 已有 TTL 和 transient failure grace。不要在每次 schema 构建里重复昂贵探测。

参考：`tools/registry.py`、`tools/terminal_tool.py`、`tools/kanban_tools.py`。

## Toolset 与 schema 稳定性

- 新工具默认不进 core toolset。
- 工具 schema 描述要稳定，动态描述用 `dynamic_schema_overrides`，且只读当前配置。
- 工具输出要控制大小，必要时用 `max_result_size_chars` 或现有 truncation helper。
- 工具错误返回结构化 JSON 或 `tool_error()`，不要让模型解析任意 stderr。

## Kanban tools

Kanban lifecycle tools 是 worker/orchestrator 专用 surface。

- worker 通过 `HERMES_KANBAN_TASK` 获得 task scope。
- worker 只能 mutate 自己的 task；跨 task destructive call 要拒绝。
- orchestrator profile 必须显式启用 `kanban` toolset。
- Humans 使用 CLI、dashboard 或 slash command，不依赖模型 tool。

参考：`tools/kanban_tools.py`、`tests/tools/test_kanban_tools.py`。

## Plugin 放置规则

- 核心自带 plugin 位于 `plugins/`，要有 `plugin.yaml` / `plugin.yml`。
- 第三方产品、外部 SaaS、vendor-specific backend 不应加入核心树；发布独立 plugin repo。
- 如果 plugin 需要新 hook，优先扩展通用 plugin surface，不要在 core 里硬编码 plugin 名称。

参考：`hermes_cli/plugins.py`、`plugins/memory/*`、`plugins/kanban/*`。

## Skill 放置规则

- 项目本地 agent skill 放在 `.agents/skills/<name>/SKILL.md`。
- 用户级 skill 放在 `~/.agents/skills/` 或 `~/.codex/skills/`。
- OpenAI/Codex plugin cache 不是 Trellis skill 的默认位置。
- 查找 Trellis skill 时，先查项目本地 `.agents/skills/`，再查项目 `.codex/skills/`、用户级目录，最后才查插件缓存。

这个规则已同步到 `AGENTS.md` 的 `Trellis Skill Lookup`。
