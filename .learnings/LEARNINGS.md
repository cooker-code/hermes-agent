# Learnings

Corrections, insights, and knowledge gaps captured during development.

**Categories**: correction | insight | knowledge_gap | best_practice

---

## [LRN-20260710-003] correction

**Logged**: 2026-07-10T15:00:00+08:00
**Priority**: high
**Status**: promoted
**Area**: infra

### Summary
判断 Trellis task 是否已归档时，必须核对用户当前可见 worktree 和分支，不能用另一个 worktree 的状态代替。

### Details
用户截图显示主工作区 `feat/kanban-worker-roster` 下仍有活动 task 目录；此前只检查了 `/tmp/hermes-agent-spec-modules` 的 `develop` worktree，并把 `develop` 已归档错误表述成当前文件树也已归档。多 worktree 仓库中，分支树状态可以不同，IDE 展示以当前打开的 worktree 为准。

### Suggested Action
回答归档状态前固定输出并核对 `pwd`、`git branch --show-current`、`git worktree list` 和当前 worktree 的 `.trellis/tasks`；如果归档只存在于另一分支，必须明确说明并同步当前分支，不能直接宣称用户看到的位置已经归档。

创建 Codex App 需要感知的独立环境时，必须使用 App 的 Worktree 或 Handoff 流程；不得用手工 `/tmp` worktree 代替 task 环境绑定。

### Metadata
- Source: user_feedback
- Related Files: .trellis/tasks
- Tags: trellis, worktree, branch, archive, verification
- Promoted: ~/.codex/AGENTS.md

---

## [LRN-20260710-002] correction

**Logged**: 2026-07-10T10:15:47+08:00
**Priority**: high
**Status**: pending
**Area**: backend

### Summary
Hermes 架构改动必须在实现前完成现状基线，并分别提供用户操作视角和方法调用视角的时序图。

### Details
用户指出近期改动缺少架构基线，导致存储模型、运行时模型和兼容层被混在一起。任何 Hermes 跨模块或配置迁移改动，在写代码前都应说明当前事实、入口、数据流、已有兼容逻辑和真实问题；时序证据必须拆成两张图：一张从用户在 UI 点击开始，覆盖可见反馈和失败表现；另一张从 endpoint 到 service/helper、配置读取、持久化和下游消费者，覆盖真实方法调用。设计阶段必须提供改动前后对照，改动完成后再用更新后的两张时序图核验实际落地。

### Suggested Action
将“现状基线 -> 用户视角时序图 -> 方法调用视角时序图 -> 问题证据 -> 方案边界 -> 前后对照 -> 目标双时序图 -> 验证与回滚”加入 Trellis 的 Hermes 架构改动检查规范，并作为进入实现阶段的硬门禁。

用户提供的图例默认只作为表达方式参考；除非用户明确提出业务语义，不得从图中的 `loop`、超时、批次等元素推导新的功能或约束。

### Metadata
- Source: user_feedback
- Related Files: .trellis/spec/hermes-python/backend/architecture-and-boundaries.md
- Tags: architecture, workflow, sequence-diagram, ui-flow, method-calls, before-after, change-gate

---

## [LRN-20260710-001] correction

**Logged**: 2026-07-10T10:12:15+08:00
**Priority**: medium
**Status**: pending
**Area**: config

### Summary
解释 profile 元数据时必须区分 canonical 存储、运行时标准结构和 legacy 兼容别名。

### Details
`agent_adapter_policy` 已迁移到 profile `config.yaml` 的 `kanban.agent_adapter`。`read_profile_meta()` 返回的 `agent_adapter_policy` 是从 canonical config 派生的标准结构，`worker_policy` 是兼容旧调用方的运行时别名；不能把这两个返回键说成当前 `profile.yaml` 的正式存储字段。`profile.yaml` 中同名键只作为 legacy migration 输入。

### Suggested Action
后续回答配置字段位置时，按“磁盘存储位置 -> 读取优先级 -> 运行时返回结构 -> legacy 兼容层”逐层核验并明确表述。

### Metadata
- Source: user_feedback
- Related Files: hermes_cli/profiles.py
- Tags: profiles, config, migration, compatibility

---
