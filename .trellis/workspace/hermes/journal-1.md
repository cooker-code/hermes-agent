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
