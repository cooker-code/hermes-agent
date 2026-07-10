# Kanban agent adapter 路由复盘与执行状态

日期：2026-07-09

## 最终结论

这次 review 后，Kanban 路由设计收敛为 profile-only：

```text
task.assignee = profile name
profile/config.yaml -> kanban.agent_adapter.primary
dispatcher -> agent adapter -> task_runs
```

用户指出的关键问题成立：之前把 `frontend -> pi` 写在 `profile.yaml.agent_adapter_policy`，而用户自然会去看 `~/.hermes/profiles/frontend/config.yaml`。现在 canonical 存储改为 profile `config.yaml`。

同时，建议 2 不再是“弱化 Lane routing”，而是删除 Lane routing 作为用户可配置概念：

- dashboard 不再展示 Lane routing。
- dashboard 不再调用 `/lanes`。
- `/lanes` 兼容接口返回 410。
- dispatcher 不再读取 `kanban.lanes` 做自动调度。
- assignee 不是已安装 profile 时，route 为 `unresolved`，不自动 spawn。

## 本次优化执行状态

| 建议 | 执行结果 |
| --- | --- |
| 统一配置源 | 已执行。`PATCH /profiles/{profile}` 保存到 `profiles/<profile>/config.yaml -> kanban.agent_adapter`。 |
| 删除 Lane routing | 已执行。UI/API 主路径和 dispatcher 主路径都删除。 |
| 外部 agent prompt 带完整上下文 | 已执行。prompt 包含 board、task、profile、adapter、workspace、标题、正文、complete/block 命令。 |
| 自动记录外部 session id | 已执行 best-effort。Codex/Pi 从本机 session jsonl 中按 task id 匹配，写入 `task_runs.external_run_id`。 |
| 完成后清理外部进程 | 已执行。done/blocked 后对仍存活的外部 adapter PID 发 SIGTERM 并记录 `worker_process_cleanup`。 |
| 部署验证命令 | 已执行。`hermes kanban diagnostics --runtime-hash` 输出 repo/installed/import hash、gateway pid/log 信息。 |

## 当前流程

```mermaid
flowchart TD
    A["Kanban task ready/review"] --> B["读取 task.assignee"]
    B --> C{"assignee 是 Hermes profile?"}
    C -- 否 --> U["route_source=unresolved; 不自动 spawn"]
    C -- 是 --> D["读取 profile/config.yaml"]
    D --> E{"kanban.agent_adapter.primary 存在?"}
    E -- 是 --> F["agent_adapter=<primary>; route_source=profile_config"]
    E -- 否 --> G["agent_adapter=hermes; route_source=profile_default"]
    F --> H["claim task; 写 task_runs route"]
    G --> H
    H --> I{"adapter"}
    I -- hermes --> J["启动 Hermes profile"]
    I -- codex/pi --> K["按 argv_template 启动外部 CLI"]
    J --> L["agent 执行并 complete/block"]
    K --> L
    L --> M["记录 external_run_id; 清理外部进程; task done/blocked"]
```

## 文件职责

| 文件 | 当前职责 |
| --- | --- |
| `hermes_cli/profiles.py` | 读取/写入 profile metadata；canonical agent adapter policy 写入 profile `config.yaml`。 |
| `hermes_cli/kanban_workers.py` | agent adapter catalog、availability、profile-only route resolver。 |
| `hermes_cli/kanban_db.py` | dispatch、spawn、prompt、task_runs、external session id、进程收口。 |
| `hermes_cli/kanban.py` | CLI 命令面，包含 `diagnostics --runtime-hash`。 |
| `plugins/kanban/dashboard/plugin_api.py` | profile/adapter API；`/lanes` 返回 410。 |
| `plugins/kanban/dashboard/dist/index.js` | Kanban dashboard UI，只保留 Profile routing 和 Agent adapters。 |

## 当前可回答的审计问题

| 问题 | 证据位置 |
| --- | --- |
| 某 task 由哪个 profile 接手？ | `task_runs.profile` |
| 实际用了哪个 agent adapter？ | `task_runs.adapter` / `task_runs.worker` |
| 路由来源是什么？ | `task_runs.route_source` |
| 外部 agent session 在哪里？ | `task_runs.external_run_id`，结合 Codex/Pi session 目录 |
| 外部进程是否清理？ | `task_events.kind=worker_process_cleanup` 与 `task_runs.metadata.process_cleanup` |
| gateway 是否跑新代码？ | `hermes kanban diagnostics --runtime-hash` |

## 仍可优化

| 方向 | 说明 |
| --- | --- |
| 自动迁移旧配置 | 可以增加一次性迁移命令，把现有 `profile.yaml.agent_adapter_policy` 移到 `config.yaml` 并清理旧字段。 |
| dashboard 显示配置文件位置 | Profile routing 行可加 tooltip：保存到 `profiles/<profile>/config.yaml -> kanban.agent_adapter.primary`。 |
| 外部 session 匹配更精确 | 当前按 task id 匹配 session jsonl；后续可接入 Codex/Pi 明确输出的 session id。 |
| 进程清理策略可配置 | 当前只 SIGTERM 并记录结果；后续可配置 grace 时间或是否 SIGKILL。 |
| route 术语继续收敛 | `WorkerRoute.worker`、`worker_pid` 是兼容字段；用户界面继续展示 `agent_adapter`。 |
