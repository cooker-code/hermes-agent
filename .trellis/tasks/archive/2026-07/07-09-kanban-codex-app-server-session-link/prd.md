# 验证 Kanban reviewer 到 Codex app-server session 链路

## Goal

把用户笔记中的手工判断沉淀成可执行任务：在 Hermes Agent 本地验证 `Kanban task -> reviewer profile -> Hermes worker session -> Codex app-server session -> ~/.codex/sessions/*.jsonl` 链路，明确自动化测试和实机烟测分别证明什么。

## Requirements

- 以 `/Users/blank/note/ima/20260709/Hermes Kanban reviewer 任务到 Codex app-server session 的链路说明.md` 为需求来源。
- 验证对象是 Hermes 默认 profile agent adapter 路径：Kanban dispatcher 启动 `hermes -p reviewer chat -q "work kanban task <id>"`，reviewer profile 再通过 `openai_runtime: codex_app_server` 进入 Codex app-server。不是裸 `codex exec`，也不是外部 `codex` agent adapter。
- 本地验证必须覆盖两层：
  - 自动化测试：不依赖真实模型或真实 Codex 登录，证明 dispatcher 的 profile、prompt、board/workspace 环境和 route 契约正确。
  - 实机烟测：用本机真实 Hermes/Codex 配置跑一个低风险 Kanban task，证明 reviewer 日志出现 `codex app-server thread started`，且 `~/.codex/sessions/...jsonl` 里能用 `originator=hermes` 和 `work kanban task <id>` 绑定回 Kanban card。
- 如发现实现缺口，优先补最小代码或测试，不新增 core model tool。
- 不覆盖或回滚工作区已有未提交改动。
- 最终输出本次实际运行的验证命令、结果、证据路径和未验证项。

## Acceptance Criteria

- [x] 任务目录包含 `prd.md`、`design.md`、`implement.md`，并说明自动化测试与实机烟测边界。
- [x] 代码或测试层面存在可重复的本地验证，覆盖 Kanban dispatcher 到 reviewer profile agent adapter 的启动契约。
- [x] 本机完成一次真实或等价的端到端烟测复核，并记录 Kanban task id、Hermes session 或日志证据、Codex session id / session 文件证据。
- [x] 运行相关测试命令，优先使用 `scripts/run_tests.sh`。
- [x] 若实机烟测因凭据、Codex 登录、模型额度或本地环境缺失失败，必须给出失败证据和下一步恢复命令，不能宣称链路已完全验证。

## Notes

- 源笔记给出的历史证据 task 为 `t_28ebfaa2`，Codex session 为 `019f4623-40e7-76a0-84f3-f06b1de82672`，但本任务要在当前仓库和本机环境重新验证。
