# Trellis Task 方向审计

## 审计时间与原则

- 时间：2026-07-10（北京时间）。
- 依据：当前 PRD/design/verification、真实未提交代码、最近本地 commit、现有 Spec 和运行态证据。
- 判断标准：任务是否仍代表 canonical 设计、是否已有完整验收证据、是否能形成单一功能提交、是否与其他任务重复。

## 删除的错误方向

| Task | 删除原因 | Canonical 替代 |
|---|---|---|
| `07-08-kanban-agent-adapter-registry` | 把 `kanban.lanes`、可写 `/lanes` 和 Lane routing UI 当目标；最终实现已明确删除该调度源 | `07-09-kanban-agent-adapter-profile-config-routing` |
| `07-08-kanban-profile-agent-adapter-policy` | 把 `profile.yaml` metadata-only policy 当 canonical，且要求不影响 dispatcher；最终 policy 写入 `profile/config.yaml` 并真实参与路由 | `07-09-kanban-agent-adapter-profile-config-routing` |
| `07-10-web-website-functional-spec` | Web Dashboard 与 Docusaurus Website 是独立 manifest、构建链和运行面，不应形成一个混合任务/commit | 拆为 `07-10-web-dashboard-functional-spec` 与 `07-10-website-functional-spec` |

已归档的 `07-10-fix-kanban-agent-adapters-endpoint-404` 仍有效；其根因是部署后进程未重启，已解除对被删除 parent 的引用。

## 已完成，应提交后 Finish

| Task | 完成证据 | 提交边界 |
|---|---|---|
| `07-09-kanban-agent-adapter-profile-config-routing` | AC 全部勾选；定向测试、profile 迁移、Gateway restart、runtime hash、真实 board dry-run、`/lanes=410` 均已记录 | Kanban profile-config、agent adapter、dispatcher、API/UI、Spec 与功能测试 |
| `07-09-kanban-agent-adapter-local-test-hermes-codex-pi` | Hermes/Codex/Pi 真实任务、fake worker smoke 和 pytest 已记录；AC 已补齐 | 独立验证记录；代码测试随主功能提交 |
| `07-10-architecture-change-sequence-diagrams` | 六项 AC 全部完成，规则已落入 `AGENTS.md` | 只提交架构时序图门禁 hunk 和本 task |
| `07-10-github-fork-upstream-baseline` | remote、双基线、Issues、个人 Issue、8 个 Mermaid 图和 live postflight 均已通过 | Fork/PR governance Spec 与本 task |

## 保留的规划任务

| Task | 结论 | 提交策略 |
|---|---|---|
| `07-10-project-architecture-functional-spec` | 保留为纯父任务，最后执行跨包验收 | 任务地图独立提交；现在不 finish |
| `07-10-global-architecture-spec` | 必需的全局入口、架构图和技术栈分层 | 独立功能提交 |
| `07-10-python-backend-functional-spec` | 技术层过宽，不符合人的功能阅读路径 | 删除并替换为 Agent Core、Kanban、Gateway 三个功能任务 |
| `07-10-desktop-functional-spec` | Electron Main/Preload、Renderer、Python backend 组成一个产品面 | 按前后端边界组织同一 task |
| `07-10-bootstrap-installer-functional-spec` | React WebView 与 Tauri/Rust 组成完整安装链路 | 按前后端边界组织同一 task |
| `07-10-shared-transport-spec` | Shared transport 是 Desktop/Web/TUI 的跨模块协议，不是用户独立功能 | 删除任务；契约并入全局 engineering 与相关功能文档 |
| `07-10-tui-ink-functional-spec` | 任务保留，但 TUI 与 Ink runtime 分两个 commit | 同 task 两个模块 commit |
| `07-10-web-dashboard-functional-spec` | 独立 Web Dashboard 运行面 | 独立功能提交 |
| `07-10-website-functional-spec` | 独立 Docusaurus 文档站 | 独立功能提交 |
| `07-10-spec-governance-integration-gate` | 治理是所有功能 Spec 的共同完成条件，不应成为人的功能入口 | 删除任务；机器检查并入全局任务，父任务负责最终验收 |
| `07-10-agent-core-runtime-functional-spec` | 对话运行时、状态与扩展的用户功能入口 | 独立功能提交 |
| `07-10-kanban-functional-spec` | Kanban Dashboard、后端与 worker adapter 的完整功能链 | 独立功能提交 |
| `07-10-gateway-platform-functional-spec` | 外部平台接入、session 与 delivery 的完整功能链 | 独立功能提交 |

## 不纳入提交

- `.learnings/`：本地代理学习记录。
- `.claude/skills/gitnexus/`：本次研究工具副本。
- `docs/session-lifecycle.md`：当前 diff 把 `gateway/session.py` 错改成 `/session.py`，不得提交。
- 泛化的前端模板 Spec：由对应 planning task 重写后再提交，避免把占位式骨架当项目事实。
