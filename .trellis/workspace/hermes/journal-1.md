# Journal - hermes (Part 1)

> AI development session journal
> Started: 2026-07-07

---



## Session 1: 验证 Kanban reviewer 到 Codex app-server 链路

**Date**: 2026-07-09
**Task**: 验证 Kanban reviewer 到 Codex app-server 链路
**Package**: hermes-python
**Branch**: `feat/kanban-worker-roster`

### Summary

按源笔记创建并执行 Trellis task，新增 reviewer profile worker 到 Codex app-server 链路合同测试，复核历史实机 session 证据，记录隔离 smoke 凭据边界，并把 route=hermes 与外部 codex adapter 的验证差异沉淀到 Kanban spec。

### Main Changes

- 新增 reviewer profile agent adapter 到 Codex app-server 的 dispatcher 合同测试。
- 记录真实 Hermes/Codex session 证据和隔离 smoke 的凭据边界。
- 将 profile runtime 与外部 Codex agent adapter 的差异写入 Kanban Spec。

### Git Commits

| Hash | Message |
|------|---------|
| `b0761f775` | (see git log) |

### Testing

- [OK] reviewer 定向测试：1 passed
- [OK] Kanban DB：227 passed
- [OK] Codex app-server runtime：93 passed

### Status

[OK] **Completed**

### Next Steps

- None - task complete


## Session 2: 修复 Kanban agent-adapters 接口 404

**Date**: 2026-07-10
**Task**: 修复 Kanban agent-adapters 接口 404
**Package**: hermes-python
**Branch**: `feat/kanban-worker-roster`

### Summary

确认已部署文件晚于 Dashboard 进程，重启 9119 运行态并验证 /agent-adapters 与兼容接口均为 200；浏览器展开 Orchestration settings 无 404；定向测试 5 passed。无源码改动，不提交混杂工作区。

### Main Changes

- 重启实际监听 9119 的 Dashboard 进程，保持原 host、port 和 `--no-open` 参数。
- 验证 `/agent-adapters`、兼容 `/worker-adapters`、profiles 和 orchestration API。
- 在浏览器展开 Orchestration settings，确认 404 和 console error 消失。

### Git Commits

(No commits - planning session)

### Testing

- [OK] Dashboard agent adapter 定向测试：5 passed
- [OK] 4 个真实 HTTP endpoint 返回 200
- [OK] 浏览器 UI 与 console 验收通过

### Status

[OK] **Completed**

### Next Steps

- None - task complete


## Session 3: 整理 Trellis 任务并按功能模块提交

**Date**: 2026-07-10
**Task**: 整理 Trellis 任务并按功能模块提交
**Package**: hermes-python
**Branch**: `feat/kanban-worker-roster`

### Summary

删除两条错误方向任务；按 Trellis 基础、Kanban 路由、实机验证、架构门禁、Spec 规划、GitHub Fork 基线、Codex app-server 配置拆分提交；归档五个已完成任务。

### Main Changes

- 审计全部活跃 Trellis task，删除两条被 canonical profile routing 方案取代的错误方向任务。
- 将混杂改动按 Trellis 基础、Kanban 路由、实机验证、架构门禁、Spec 规划、GitHub 工作流和 Codex runtime 拆分提交。
- 拆开 Web Dashboard 与 Website 的 Spec 子任务，保留 9 个待实施子任务和 1 个父任务。
- 将 5 个验收完成的 task 写入对应工作提交并归档到 `archive/2026-07/`。

### Git Commits

| Hash | Message |
|------|---------|
| `e456ac01d` | `chore(trellis): 初始化项目级工作流工具` |
| `1d7c16cda` | `feat(trellis-task): 完成 Kanban profile agent adapter 路由` |
| `9c6ea2aa3` | `test(trellis-task): 完成 Hermes Codex Pi adapter 实机验证` |
| `fe67f67fa` | `chore(trellis-task): 归档 agent-adapters 接口运行态修复` |
| `f2db8e4c4` | `docs(trellis-task): 固化架构改动双视角时序图门禁` |
| `5c93eaaba` | `docs(trellis): 规划全项目架构与功能 Spec` |
| `a66e666d3` | `docs(trellis-task): 建立个人 Fork 与 upstream PR 基线` |
| `01928cad1` | `fix(trellis-task): 支持配置 Codex app-server 二进制` |

### Testing

- [OK] Kanban worker routes、DB 与 CLI：288 passed。
- [OK] profiles 与 Dashboard：270 passed。
- [OK] Codex runtime：125 passed；相关模块 `py_compile` 和 JavaScript `node --check` 通过。
- [OK] Codex task 的 4 张 Mermaid 时序图成功渲染；相关 Trellis task context 全部 validate 通过。

### Status

[OK] **Completed**

### Next Steps

- 按父任务中的子任务顺序继续完成各功能域 Spec；提交 PR 前从最新 `upstream/develop` 构造干净分支并复验。


## Session 4: 按功能模块完成 Hermes 全项目 Spec

**Date**: 2026-07-10
**Task**: 按功能模块完成 Hermes 全项目 Spec
**Package**: hermes-python
**Branch**: `develop`

### Summary

将九个 Trellis 子任务调整为全局入口加八个功能模块；并行研究 Agent Core、Kanban、Gateway、Desktop、Installer、TUI、Web Dashboard、Website，落地人类可读 Spec、Mermaid 图、Spec 同步检查与 CI 门禁，完成验证并归档全部子任务和父任务。

### Main Changes

(Add details)

### Git Commits

| Hash | Message |
|------|---------|
| `d8b0d18e7` | (see git log) |
| `82062a7fa` | (see git log) |
| `becfc265f` | (see git log) |
| `eb8b0f949` | (see git log) |
| `277d1432e` | (see git log) |
| `17189e0e2` | (see git log) |
| `d68203ec9` | (see git log) |
| `231b57856` | (see git log) |
| `b86daf8a0` | (see git log) |
| `59849385f` | (see git log) |

### Testing

- [OK] (Add test results)

### Status

[OK] **Completed**

### Next Steps

- None - task complete
