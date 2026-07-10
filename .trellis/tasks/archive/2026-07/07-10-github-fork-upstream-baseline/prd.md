# 建立个人 Fork、upstream 与 PR 基线

## Goal

在不破坏当前工作区和二开分支的前提下，把 GitHub 仓库模型调整为“官方只读 upstream + 个人可写 origin + main 官方镜像 + develop 二开集成”，并建立个人 Issue/PR 的可追踪入口。

## Requirements

- 将本地 `origin` 指向 `cooker-code/hermes-agent`，将官方 `NousResearch/hermes-agent` 保留为只读 `upstream`。
- 禁止 upstream push；所有外部写操作显式限定个人仓库。
- 无强制覆盖地同步个人 `main` 到最新官方 `main`，从最新官方基线创建 `develop` 并设为个人仓库默认分支。
- 启用个人 Issues，创建/配置二开 Issue 入口，并将本父任务登记为“二开专属需求”。
- 保留当前 `feat/kanban-worker-roster`、其 5 个净新增提交和全部未提交内容；不把它们直接混入新 `develop`。
- 编写 `.trellis/spec/hermes-python/governance/github-fork-workflow.md` 可执行契约，包含 remote、分支、Issue、PR、upstream sync 与回滚图；同时用 `.trellis/spec/guides/github-fork-workflow.md` 提供短检查入口。

## Out of Scope

- 不向官方仓库创建 Issue/PR、推送分支或修改设置。
- 不在本任务中迁移当前 Kanban 功能提交；它们后续按完整功能单独 PR。

## Acceptance Criteria

- [x] `git remote -v` 显示个人 `origin` 和官方 `upstream`，upstream push 被禁用。
- [x] 个人 `main` 与官方 `main` 对齐，个人 `develop` 从最新官方基线创建并成为默认分支。
- [x] 个人 Issues 已启用，当前父任务已有个人 Issue 且包含 upstream 判定、Trellis task 与验收标准。
- [x] 当前工作分支、5 个净新增提交和未提交文件均未丢失或被覆盖。
- [x] GitHub Fork 工作流 Spec 含流程图、时序图、命令检查和失败回滚。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
