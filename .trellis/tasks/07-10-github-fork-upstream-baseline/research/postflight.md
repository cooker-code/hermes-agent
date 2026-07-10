# GitHub Fork 基线迁移后验证

## 验证时间与边界

- 2026-07-10 11:18（北京时间）。
- 本次外部写操作仅指向 `cooker-code/hermes-agent`：同步个人 `main`、创建个人 `develop`、修改个人默认分支、启用个人 Issues、创建个人 Issue #1。
- 对 `NousResearch/hermes-agent` 只执行读取和 fetch；没有创建官方 Issue/PR、修改 ref/settings 或 push。

## 本地 Git 结果

~~~text
branch: feat/kanban-worker-roster
HEAD: 2089be42e79aafe633538ca67bbcfe0033971506
upstream/main...HEAD: 164 behind, 5 ahead

origin fetch/push: https://github.com/cooker-code/hermes-agent.git
upstream fetch: https://github.com/NousResearch/hermes-agent.git
upstream push: no_push
remote.pushDefault: origin
~~~

当前 5 个净新增提交仍完整保留：

~~~text
2089be42e chore(task): keep active trellis tasks local
c778e99e1 chore: record journal
ce54c64c6 chore(task): archive 07-09-kanban-codex-app-server-session-link
b0761f775 test(kanban): 固化 reviewer app-server 链路验证
49605405f feat(kanban): 增加 profile worker policy 元数据
~~~

remote-only 操作前后曾单独采样工作区：两次均为 264 个 porcelain 路径，SHA-256 均为 `28f84dde0e7976c74d8dd03a14922a61b44a202629717dffcd195330983a7f6a`。这证明 remote 迁移没有修改 index 或工作区文件。

初次文档采样为 265 个路径；完成治理层 Code-Spec 拆分后的最终采样为 268 个路径，SHA-256 为 `6aed7d0217860dd7db9a6f1d4130f2d0e1245d9cd1ae437207848a403b8ab63d`。新增路径来自本任务的 Spec 与 task 证据，当前 branch 和 HEAD 始终未变化。原有产品代码脏文件未被 reset、stash、checkout、merge 或 rebase。

## GitHub 结果

三个远端基线 ref 已对齐：

~~~text
upstream/main  1a477697156cd50a3c2fc5d6a10af6ca89f02d06
origin/main    1a477697156cd50a3c2fc5d6a10af6ca89f02d06
origin/develop 1a477697156cd50a3c2fc5d6a10af6ca89f02d06
~~~

个人 Fork 元数据：

~~~json
{
  "nameWithOwner": "cooker-code/hermes-agent",
  "isFork": true,
  "parent": "NousResearch/hermes-agent",
  "defaultBranch": "develop",
  "hasIssuesEnabled": true
}
~~~

个人需求入口：

- Issue：[`cooker-code/hermes-agent#1`](https://github.com/cooker-code/hermes-agent/issues/1)
- 状态：`OPEN`
- 分类：`second-development` / 二开专属需求
- Assignee：`cooker-code`
- 已包含 upstream SHA、官方只读边界、Trellis 父/子任务、目标、非目标和验收标准。

## Spec 结果

- 新增 `.trellis/spec/hermes-python/governance/github-fork-workflow.md` 可执行契约和对应 governance index。
- 新增 `.trellis/spec/guides/github-fork-workflow.md` 短检查入口，并增量更新 guides index 导航与使用触发器。
- 治理层工作流 Spec 包含 7 个 Mermaid 图：remote/branch 拓扑、首次初始化双视角、Issue 判定、功能 PR、日常同步双视角；短指南另含 1 个总览图。
- 治理层 7 个和短指南 1 个 Mermaid 代码块已用项目锁定范围内的 Mermaid `11.15.0` 逐块执行 `parse()`，8 个全部通过。
- 文档同时包含命令模板、凭据边界、PR 准入、失败处理、回滚和 Spec 更新触发条件。

## 结论

目标状态已经建立：官方仓库是本地只读 `upstream`，个人仓库是唯一默认写入 `origin`；个人 `main` 是官方镜像，`develop` 是二开默认分支；当前 WIP 继续留在原分支，未进入新基线。
