# 本地验证 Hermes Codex Pi Kanban agent adapter 路由

## Goal

补齐并执行 Kanban agent adapter 路由的本地自动化测试，覆盖 `hermes`、`codex`、`pi` 三条 agent adapter 链路，确保 dispatcher 能在不真实消耗模型额度的前提下验证命令模板、路由元数据、Kanban 环境变量和任务提示词契约。

## Requirements

- 参照本地 `data-analysis-template` board 中已完成的两张卡：
  - `t_877585f3`：`data-engineer` assignee，完成“查询斑马体验课最近一周每天的订单量”。
  - `t_28ebfaa2`：`reviewer` assignee，完成“查询斑马百科最近一周每日订单量”。
- 本地测试必须覆盖：
  - `hermes`：legacy/profile lane 路由到 Hermes profile agent adapter，并携带共享 Kanban board/run 环境。
  - `codex`：外部 agent adapter 通过 `argv_template` 启动，使用 task prompt、workspace、board、run、claim、context/reasoning 参数。
  - `pi`：外部 agent adapter 按同一 adapter 契约启动；本地配置中 `pi` 已启用，命令为 `/Users/blank/.npm-global/bin/pi`，模板使用 `--thinking {reasoning_effort}`。
- 不测试 `claude-code`，也不执行任何会消耗 Claude Code 额度的命令。
- 自动化测试应使用 fake executable / fake `subprocess.Popen`，只验证本地路由和 spawn 契约，不真实调用模型。
- 本地验证需要检查真实配置中的 `hermes`、`codex`、`pi` 命令存在且可执行，但不启动真实 agent 对话。

## Acceptance Criteria

- [x] 新增或补强的 pytest 用例覆盖 `hermes`、`codex`、`pi` 三条链路。
- [x] 用例明确排除 `claude-code`，不会通过测试触发 Claude Code。
- [x] `codex` 和 `pi` 用例断言生成的 argv、cwd、log/env、Kanban task/run/claim/board 元数据。
- [x] `hermes` 用例继续断言 reviewer/profile agent adapter prompt 与 board/run 环境。
- [x] 本地运行目标测试通过。
- [x] 验证记录写入 task 目录，包含命令、结果和未覆盖边界。

## Notes

- 当前任务只做本地测试与测试契约沉淀，不修改真实用户配置，不启动真实 `codex` / `pi` / `claude-code` 模型会话。
