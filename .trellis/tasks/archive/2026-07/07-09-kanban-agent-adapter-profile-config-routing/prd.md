# Remove Kanban lane routing and move agent adapter policy into profile config

## Goal

收敛 Kanban agent adapter 路由模型：删除 Lane routing 作为用户可配置概念，dispatcher 只按 task assignee 对应的 Hermes profile 路由；profile 的 Kanban agent adapter policy 统一写入该 profile 的 `config.yaml`，`profile.yaml` 回到描述性 metadata 职责。

## Requirements

- 删除 Kanban dashboard、API 新接口和调度主路径里的 Lane routing 概念；旧配置只能作为兼容输入，不再作为新 UI/API 的主配置面。
- 将 profile 默认 agent adapter 配置迁移到 `~/.hermes/profiles/<profile>/config.yaml` 的 `kanban.agent_adapter` 下。
- `profile.yaml` 不再作为新写入的 agent adapter policy 位置；已有 `profile.yaml` legacy policy 允许被读取用于兼容和迁移。
- dispatcher 只把 assignee 解析为 profile；若 assignee 不是 profile，不自动 spawn，并给出可诊断原因。
- 外部 agent adapter prompt 必须包含 board、task、profile、adapter、任务正文，以及 complete/block 命令提示。
- 外部 agent adapter 运行完成后，尽量把 Codex/Pi/Hermes 的外部 session id 写入 `task_runs.external_run_id`。
- 任务完成或阻塞后，如果对应外部进程仍存活，dispatcher 或完成路径应尝试温和终止并记录结果。
- 增加运行态 hash 诊断命令，能对比当前 repo、安装目录、gateway 进程和导入路径，避免“代码已改但服务仍跑旧版本”。
- 保留旧字段/旧配置的兼容读取，避免已有用户配置直接失效；但文档和 UI 只展示新命名和新配置位置。

## Acceptance Criteria

- [x] Dashboard 不再展示 Lane routing / explicit lane route，也不再调用 `/lanes` 作为常规配置面。
- [x] `PATCH /profiles/{profile}` 保存 agent adapter policy 到 profile `config.yaml`，`GET /profiles` 从 `config.yaml` 返回新 policy。
- [x] `resolve_worker_route()` 对 profile assignee 返回 `route_source=profile_config`；对非 profile assignee 返回不可自动 spawn。
- [x] 外部 Codex/Pi adapter spawn prompt 含完整 task 上下文和 complete/block 命令。
- [x] 完成或阻塞 task 后能触发外部进程清理逻辑，且不会影响已退出进程。
- [x] `task_runs.external_run_id` 能通过可测试的 adapter-specific 解析逻辑 best-effort 填充。
- [x] `hermes kanban diagnostics --runtime-hash` 或等效子命令可输出 repo/installed hash、gateway pid、import path。
- [x] 目标测试通过，且部署到本机 Hermes runtime 后重启 gateway 做真实命令验证。

## Notes

- 这次用户明确要求“新建 task 去执行”，并明确建议 2 要直接删除 Lane routing 概念。
