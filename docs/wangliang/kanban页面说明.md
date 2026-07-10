# Kanban 页面说明

日期：2026-07-09

## 当前结论

Kanban 页面是多 agent 工作流调度面。当前调度主线已经收敛为：

```text
task.assignee = Hermes profile 名称
  -> profiles/<profile>/config.yaml
  -> kanban.agent_adapter.primary
  -> hermes / codex / pi agent adapter
  -> task_runs 记录 profile、agent_adapter、route_source、external_run_id
```

不再使用 Lane routing 作为用户可配置概念。旧 `kanban.lanes` 配置可以留在磁盘上作为历史兼容输入，但 dispatcher 主路径不读取它；dashboard 也不再展示或保存 `/lanes`。

## 配置边界

| 对象 | 位置 | 作用 |
| --- | --- | --- |
| Profile 模型/runtime/toolsets | `~/.hermes/profiles/<profile>/config.yaml` | Hermes profile 自己运行时的配置。 |
| Profile 描述 | `~/.hermes/profiles/<profile>/profile.yaml` | 只放 `description`、`description_auto` 等 metadata。 |
| Kanban agent adapter policy | `~/.hermes/profiles/<profile>/config.yaml -> kanban.agent_adapter` | Kanban dispatcher 给该 profile 启动哪个 agent adapter。 |
| Agent adapter catalog/config | `~/.hermes/config.yaml -> kanban.agent_adapters` | 各执行器的启用、命令、argv template、context、reasoning。 |
| Task route / run history | Kanban DB `tasks`、`task_runs` | 记录某个 task 实际解析和运行证据。 |

Profile 的 agent adapter policy 例子：

```yaml
kanban:
  agent_adapter:
    primary: pi
    preferred:
      - pi
      - codex
    notes: "frontend task 默认交给 Pi"
```

API 仍返回标准化字段：

```json
{
  "primary_agent_adapter": "pi",
  "preferred_external_agent_adapters": ["pi", "codex"],
  "external_agent_adapter_usage": "frontend task 默认交给 Pi"
}
```

## Orchestration Settings

| 区块 | 作用 |
| --- | --- |
| `Orchestrator profile` | 指定谁负责拆任务、判断根任务是否完成。 |
| `Default assignee` | 新任务没有 assignee 时默认分给哪个 profile。 |
| `Auto decompose` | 是否自动拆 triage 任务。 |
| `Profile routing` | 展示 profile 描述，并编辑 `config.yaml -> kanban.agent_adapter.primary`。 |
| `Agent adapters` | 配置 `hermes`、`codex`、`pi` 等执行器如何启动。 |

`Profile routing` 是当前唯一的 profile 级 Kanban 路由配置入口。它不会修改模型/runtime；模型/runtime 仍由同一个 profile 的 `config.yaml` 其他字段决定。

## Agent Adapters

Agent adapter 是 dispatcher 会启动的执行器。

| Adapter | 含义 |
| --- | --- |
| `hermes` | 启动 Hermes profile，本身再按该 profile 的模型/runtime 执行。 |
| `codex` | 按 `kanban.agent_adapters.codex.argv_template` 启动 Codex CLI。 |
| `pi` | 按 `kanban.agent_adapters.pi.argv_template` 启动 Pi。 |
| `claude-code` | 保留 catalog，但本轮不验证额度相关路径。 |

外部 adapter 的 prompt 会带完整上下文：board、task、profile、adapter、workspace、任务标题/正文，以及 complete/block 命令。完成或阻塞后，dispatcher 会 best-effort 记录 `external_run_id` 并清理仍存活的外部进程。

## Task Route

Task route 是某个任务在运行时解析出的调度结果。示例：

```text
assignee=frontend
profile=frontend
agent_adapter=pi
route_source=profile_config
spawnable=true
```

主要字段：

| 字段 | 含义 |
| --- | --- |
| `profile` | assignee 对应的 Hermes profile。 |
| `agent_adapter` / `adapter` | 实际执行器 id。 |
| `route_source` | `profile_config`、`profile_policy_legacy`、`profile_default` 或 `unresolved`。 |
| `spawnable` | dispatcher 是否可以自动启动。 |
| `reason` | 不能启动时的原因。 |

如果 assignee 不是已安装 profile，route 为 `unresolved`，dispatcher 不会自动 spawn。

## 诊断与部署验证

本机部署验证不要只跑 pytest。需要确认 gateway 实际加载的是新 runtime：

```bash
hermes kanban diagnostics --runtime-hash
```

它会输出 `hermes_cli/kanban_db.py` 的导入路径、当前工作区/安装目录 hash、gateway 进程和日志时间。部署后要重启 gateway 再跑一次，确认 repo 与安装目录一致。
