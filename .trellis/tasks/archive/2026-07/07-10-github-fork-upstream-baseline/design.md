# 建立个人 Fork、upstream 与 PR 基线：技术设计

## 1. 迁移前事实（前置快照）

- 官方仓库：`NousResearch/hermes-agent`。
- 个人 Fork：`cooker-code/hermes-agent`，已存在且 parent 为官方仓库。
- 当前本地只有 `origin`，fetch/push 均指向官方；`upstream` 不存在。
- 个人 Fork 的 Issues 当前关闭，默认分支是 `main`，`main` 严重落后官方。
- 前置快照记录时，当前分支相对官方 `main` 落后 110 个提交、领先 5 个提交；执行期官方继续前进，最终复核为落后 164、领先 5。稳定事实是 5 个本地净新增提交，behind 数只作时点证据。
- 工作区有 61+ 个未提交路径，不能切分支、reset、stash 或在当前 checkout 合并 upstream。
- 当前 5 个净新增提交保留原分支，后续单独 rebase/验证/PR，不进入初始 `develop`。

## 2. 目标状态

| 对象 | 目标 |
|---|---|
| 本地 `origin` | `https://github.com/cooker-code/hermes-agent.git`，唯一写入 remote |
| 本地 `upstream` | `https://github.com/NousResearch/hermes-agent.git`，fetch only |
| 默认 push 目标 | `remote.pushDefault=origin`；未显式指定 remote 时仍只写个人仓库 |
| 个人 `main` | 与官方 `main` 快进对齐，不含二开提交 |
| 个人 `develop` | 从执行时最新官方 `main` 创建，个人默认分支 |
| 个人 Issues | 启用；记录二开需求、upstream 判定和验收 |
| 当前功能分支 | HEAD、5 个提交和全部未提交文件保持不变 |

## 3. 迁移前用户视角时序

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Local as 本地 feat/kanban-worker-roster
    participant Origin as origin=官方仓库
    participant Fork as cooker-code/hermes-agent

    Dev->>Local: 完成本地二开
    Dev->>Origin: 尝试检查 push/PR 目标
    Origin-->>Dev: 无官方写权限或不应写官方
    Dev->>Fork: 查找个人协作入口
    Fork-->>Dev: Fork 存在，但 main 陈旧、Issues 关闭
    Dev-->>Dev: 无稳定的 Issue→PR→upstream 同步闭环
```

## 4. 迁移前方法调用视角时序

```mermaid
sequenceDiagram
    autonumber
    participant Git as git
    participant Config as .git/config
    participant Official as github.com/NousResearch/hermes-agent
    participant Personal as github.com/cooker-code/hermes-agent

    Git->>Config: remote get-url origin
    Config-->>Git: official URL (fetch + push)
    Git->>Official: fetch origin main
    Official-->>Git: 最新官方 ref
    Git->>Config: remote get-url upstream
    Config-->>Git: remote 不存在
    Git->>Personal: 无本地 remote 绑定
    Personal-->>Git: main 严重落后、Issues=false
```

## 5. 目标用户视角时序

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Up as upstream/main
    participant Issue as 个人 Issue
    participant Task as Trellis task
    participant Feature as feature/*
    participant CI as 个人 CI
    participant Develop as origin/develop

    Dev->>Up: 同步并基于最新官方代码判定问题
    Dev->>Issue: 创建/关联二开 Issue
    Issue->>Task: 记录需求、基线和验收
    Task->>Feature: 创建单功能分支
    Feature->>Feature: 实现 + 本地实验 + 测试 + Spec
    Feature->>CI: push 到个人仓库
    CI-->>Dev: 全部 checks 通过
    Dev->>Develop: 创建个人 PR
    Develop-->>Issue: 合并并回填结果
```

## 6. 目标方法调用视角时序

```mermaid
sequenceDiagram
    autonumber
    participant GH as gh / GitHub API
    participant Official as NousResearch/hermes-agent
    participant Personal as cooker-code/hermes-agent
    participant Git as git
    participant Config as .git/config

    GH->>Official: 读取 main SHA
    GH->>Personal: repo sync --branch main
    Personal-->>GH: fast-forward main
    GH->>Personal: create refs/heads/develop at main SHA
    GH->>Personal: enable Issues + set default=develop
    Git->>Config: remote rename origin upstream
    Git->>Config: set upstream pushurl=no_push
    Git->>Config: add origin=personal URL
    Git->>Official: fetch upstream main
    Git->>Personal: fetch origin main/develop
    GH->>Personal: create personal Issue
    Personal-->>GH: Issue URL
```

## 7. 操作顺序与事务边界

1. 先写本地/远端快照，记录可回滚 SHA 和 remote。
2. 再用显式仓库名同步个人 remote `main`；不依赖当前本地 `origin`。
3. 确认个人 `main` 与官方一致后创建 `develop`；如果已存在且 SHA 不一致，停止而非覆盖。
4. 启用 Issues、把默认分支改为 `develop`。
5. 最后重写本地 remote 角色；该操作不切分支、不改 index、不碰工作区。
6. 创建个人 Issue，回写 task metadata。
7. 编写 GitHub Fork 治理层可执行 Spec 和短思考指南，并增量加入 guides index。
8. 逐项验证远端、本地分支、工作区和 Issue。

## 8. 外部写操作清单

| 操作 | 目标 | 允许 | 回滚 |
|---|---|---|---|
| 同步 `main` | `cooker-code/hermes-agent` | 仅 fast-forward，无 `--force` | 同步前记录 personal main SHA；异常立即停止 |
| 创建 `develop` | 个人仓库 | SHA 必须等于同步后的 personal main | 未被使用时删除 branch |
| 修改默认分支 | 个人仓库 | `main → develop` | 改回 `main` |
| 启用 Issues | 个人仓库 | `has_issues=true` | 可关闭，但保留已建 Issue 记录 |
| 创建 Issue | 个人仓库 | 当前父任务的二开需求 | 误建时关闭并说明 |
| 修改 remote | 本地 `.git/config` | origin=personal，upstream=official | 按快照恢复 URL |

禁止：官方 Issue/PR、官方 branch/ref、官方 repo settings、任何 upstream push。

## 9. Remote 保护

目标 remote 配置：

```text
origin.fetch  = https://github.com/cooker-code/hermes-agent.git
origin.push   = https://github.com/cooker-code/hermes-agent.git
upstream.fetch = https://github.com/NousResearch/hermes-agent.git
upstream.push  = no_push
remote.pushDefault = origin
```

`no_push` 是故意的无效 push URL，使误执行 `git push upstream ...` 在本地失败；fetch URL 不受影响。

## 10. develop 初始化策略

- 先执行无 force 的 `gh repo sync cooker-code/hermes-agent --branch main`。
- 查询同步后的 personal main SHA，并确认等于 official main SHA。
- 如果 `develop` 不存在，在该 SHA 创建。
- 如果 `develop` 已存在：
  - 相同 SHA：复用。
  - 不同 SHA：停止并报告，不更新 ref。
- 将个人默认分支设为 `develop`。
- 当前本地 5 个净新增提交不参与初始化；它们保留在原分支。

## 11. Issue 设计

当前父任务的个人 Issue 分类：`二开专属需求`。

Issue 至少包含：

- upstream 仓库与执行时 main SHA。
- 判定结果：不是已知单点 bug，而是个人二开工程治理需求。
- 目标：图表化全项目 Spec、语义同步门禁、个人 Fork/PR/upstream 工作流。
- Trellis parent task 与九个子任务名称。
- 验收标准和非目标。
- 目标分支 `develop`。
- 官方写操作边界。

## 12. Spec 交付

新增 `.trellis/spec/hermes-python/governance/github-fork-workflow.md` 可执行契约：

- remote/branch 拓扑图。
- Issue→task→feature→CI→PR 流程图。
- upstream sync 用户/方法时序。
- 首次初始化和日常同步命令。
- PR 准入清单。
- 失败/冲突/回滚。
- 哪些 Git/GitHub 变更必须同步本页。

新增 `.trellis/spec/guides/github-fork-workflow.md` 作为短检查清单，链接到上述可执行契约。现有 `guides/index.md` 只增量增加入口；全局重构留给后续子任务。

## 13. 验证与停止条件

停止而不继续写入的条件：

- personal `main` 不能 fast-forward。
- personal/official main SHA 同步后仍不一致。
- `develop` 已存在且指向其他历史。
- GitHub API 当前登录身份不是 `cooker-code`。
- remote 变更后 upstream fetch 或 origin fetch 失败。
- 当前 branch、HEAD、ahead/behind 或 status 与快照不一致。

## 14. 回滚

- Remote：使用快照把官方 URL 恢复为原 `origin`，删除错误 remote。
- 默认分支：改回 `main`。
- Issues：关闭误建 Issue 并说明；必要时重新关闭 Issues。
- `develop`：仅在无提交/PR/消费者时删除误建 ref。
- `main`：绝不使用 force 回滚；若 fast-forward 结果有疑问，停止并人工核验 Fork network。
