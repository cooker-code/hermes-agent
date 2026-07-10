# Hermes Kanban profile / agent adapter 分层设计

更新时间：2026-07-09

## 当前结论

Hermes Kanban 路由分两层：

```text
profile = 业务角色 / 规范上下文
agent adapter = 实际执行主体 / 工具链
```

当前主路径：

```text
task.assignee 必须是 profile 名称
profile/config.yaml -> kanban.agent_adapter.primary 决定执行器
dispatcher 启动 hermes / codex / pi
task_runs 记录 profile、agent_adapter、route_source、external_run_id
```

不再设计业务 lane registry。`kanban.lanes` 不作为新调度入口。

## Profile：业务角色

profile 描述“这类任务应该按什么规范做”。它承载：

- 业务职责：前端、后端、数据工程、内容创作、投研、review。
- 口径与验收标准：SQL 口径、工程测试要求、内容风格。
- Skills / memory / SOUL：该角色长期积累的上下文。
- Hermes 运行配置：模型、provider、runtime、toolsets。
- Kanban agent adapter policy：该 profile 的 Kanban 任务默认交给哪个执行器。

命名优先使用业务角色：

```text
frontend
backend
data-engineer
code-engineer
content-writer
finance
reviewer
```

## Agent Adapter：执行主体

agent adapter 描述“实际由什么东西执行”。它承载：

- spawn mechanism：如何启动进程。
- argv template：如何把 task/profile/workspace/board/prompt 填入命令。
- lifecycle handoff：如何通过 Kanban complete/block 收口。
- 日志、外部 session id、进程清理、超时和失败诊断。

当前内置执行器：

```text
hermes
codex
pi
claude-code
```

## 配置方式

Profile 描述仍在 `profile.yaml`：

```yaml
description: 前端工程 profile；负责用户界面、交互体验、React/TypeScript。
description_auto: false
```

Kanban agent adapter policy 在 profile `config.yaml`：

```yaml
kanban:
  agent_adapter:
    primary: pi
    preferred:
      - pi
      - codex
    notes: "frontend task 默认交给 Pi"
```

全局 adapter 启动配置在 `~/.hermes/config.yaml`：

```yaml
kanban:
  agent_adapters:
    pi:
      enabled: true
      command: pi
      argv_template:
        - "{command}"
        - "--print"
        - "{prompt}"
      reasoning_effort: high
```

## 推荐路由规则

| 任务类型 | assignee/profile | primary agent adapter |
|---|---|---|
| 数仓 SQL、Trino 查询、ETL、Change 排障 | `data-engineer` | `hermes` |
| 前端 UI、交互、样式、可视化页面 | `frontend` | `pi` |
| 后端 API、服务逻辑、工程修复 | `backend` | `codex` |
| 内容创作、文章整理、报告输出 | `content-writer` | `hermes` |
| 投研、组合复盘、风险提醒 | `finance` | `hermes` |
| 审查 / review / 验收 | `reviewer` | `hermes` 或 `codex`，按 profile config 决定 |

## 外部 agent adapter 的正确使用方式

外部 agent adapter 可以直接作为 Kanban run 的执行主体，但必须满足生命周期契约：

1. dispatcher claim task，并写入 `task_runs.profile/adapter/route_source`。
2. dispatcher 传入完整 prompt：board、task、profile、adapter、workspace、任务正文、complete/block 命令。
3. 外部 agent 执行任务后调用 `hermes kanban complete` 或 `hermes kanban block`。
4. Hermes best-effort 解析外部 session id，写入 `task_runs.external_run_id`。
5. 任务 done/blocked 后，Hermes 对仍存活的外部进程发 SIGTERM，并记录 cleanup 事件。

外部 agent 不应绕过 Kanban 生命周期自行改 DB。

## 设计边界

- `profile.yaml` 不写新的 `agent_adapter_policy`。
- `worker_policy`、`primary_worker`、`profile.yaml.agent_adapter_policy` 只作为 legacy 兼容读取。
- `WorkerRoute.worker`、`worker_pid` 是兼容字段；用户可见文案统一叫 `agent adapter`。
- assignee 不是 profile 时不自动 spawn；需要先创建/配置 profile。

## 诊断

部署后必须验证实际 gateway runtime：

```bash
hermes kanban diagnostics --runtime-hash
```

它用于确认 repo 与安装目录的 `kanban_db.py` hash、gateway 进程和导入路径，避免只改工作区代码但 gateway 仍运行旧版本。
