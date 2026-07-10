# GitHub Fork 二开与 PR 工作流

## 1. Scope / Trigger

本规范定义 Hermes Agent 个人二开的 GitHub 边界和交付流程，确保：

- 官方代码持续可同步。
- 所有写入只进入个人仓库。
- 所有二开内容只集成到 `develop`，官方镜像 `main` 不承载二开提交。
- 每个改动先判定 Issue，再形成单一完整功能 PR。
- 本地实验、测试、Spec 和 CI 通过后才进入 PR。
- 官方实现同类能力后，能够定位并淘汰二开补丁。

适用仓库：

- 官方：`NousResearch/hermes-agent`。
- 个人：`cooker-code/hermes-agent`。

触发本规范的变更：remote/branch 职责、GitHub Issue/PR 流程、upstream 同步、凭据选择、PR 准入或回滚策略变化。仅修改产品代码但准备进入个人 PR 时，也必须执行本规范的 Issue 判定和验证契约。

## 2. Signatures

| 动作 | 命令/API 签名 | 成功结果 |
|---|---|---|
| 验证写入身份 | `env -u GITHUB_TOKEN gh api user --jq .login` | 精确返回 `cooker-code` |
| 同步个人镜像 | `gh repo sync cooker-code/hermes-agent --branch main` | 个人 `main` 无 force 快进到官方 SHA |
| 创建二开基线 | `POST /repos/cooker-code/hermes-agent/git/refs`，`ref=refs/heads/develop` | `develop` 指向已验证的 personal main SHA |
| 配置个人仓库 | `gh repo edit cooker-code/hermes-agent --default-branch develop --enable-issues` | 默认分支和 Issues 状态同时可读验证 |
| 保护官方 remote | `git remote set-url --push upstream no_push` | 任何 `git push upstream` 在本地失败 |
| 固定默认写入 | `git config remote.pushDefault origin` | 未显式指定 remote 的 push 选择个人仓库 |
| 创建功能 PR | `gh pr create --repo cooker-code/hermes-agent --base develop --head <feature>` | PR 只存在于个人 Fork，且目标为 `develop` |

所有 GitHub 写命令都必须显式包含 `cooker-code/hermes-agent`；官方仓库只允许 read/list/view/search 和 Git fetch。

## 3. Contracts

### Remote 与分支拓扑

```mermaid
flowchart LR
    U["upstream/main<br/>官方权威基线"] -->|只读 fetch| OM["origin/main<br/>官方干净镜像"]
    OM -->|初始化或 sync PR| OD["origin/develop<br/>个人默认分支"]
    OD --> F["feature/*<br/>单一 Issue / 可选 Trellis task"]
    F -->|个人仓库 PR + CI| OD
    U -.->|搜索 Issue / PR / commit| I["官方证据"]
    I --> PI["个人 Issue"]
    PI --> F
```

| 名称 | 指向 | 允许操作 | 禁止操作 |
|---|---|---|---|
| `upstream` | `NousResearch/hermes-agent` | fetch、compare、Issue/PR/commit 检索 | push、创建官方 Issue/PR、修改官方设置 |
| `origin` | `cooker-code/hermes-agent` | push feature、创建个人 Issue/PR、同步个人 main | 把二开提交直接写进 main |
| `main` | 官方镜像；等同用户所称 `master` 基线 | 只允许无 force 快进到 `upstream/main` | 任何二开 commit、feature/develop merge、squash、rebase、force push |
| `develop` | 唯一二开集成分支 | 接收验证通过的功能分支、二开配置、Spec 和 Hook | 未验证的直接合入、反向合入 `main` |
| `feature/*` | 单一完整功能 | 实现、实验、测试、Spec | 混合多个无关需求 |

### 为什么采用双基线

`main` 保持官方镜像，可直接回答“官方现在是什么”；`develop` 保留全部个人二开，可直接回答“个人版本增加了什么”。本仓库官方默认分支名是 `main`；其他环境若称为 `master`，也必须执行同一镜像契约。

如果把二开提交直接放进 `main`：

- Fork 的 “Sync fork” 会变成冲突操作。
- 官方新增代码与个人补丁难以区分。
- 某项二开何时可被官方实现替代很难判断。
- PR base 不再代表稳定的个人集成基线。

### 首次初始化：用户视角

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Official as 官方 upstream
    participant Main as 个人 main
    participant Develop as 个人 develop
    participant Issue as 个人 Issue

    Dev->>Official: 核对最新 main 和 Fork parent
    Dev->>Main: 无 force 同步官方 main
    Main-->>Dev: 返回与官方一致的 SHA
    Dev->>Develop: 从该 SHA 创建二开基线
    Dev->>Develop: 设为个人默认分支
    Dev->>Issue: 启用 Issues 并登记二开需求
    Issue-->>Dev: 返回可追踪 Issue URL
```

### 首次初始化：方法调用视角

```mermaid
sequenceDiagram
    autonumber
    participant GH as gh / GitHub API
    participant Official as NousResearch/hermes-agent
    participant Personal as cooker-code/hermes-agent
    participant Git as git
    participant Config as .git/config

    GH->>Official: GET branches/main
    GH->>Personal: POST merge-upstream(main)
    Personal-->>GH: fast-forward main
    GH->>Personal: POST git/refs refs/heads/develop
    GH->>Personal: PATCH default_branch=develop, has_issues=true
    Git->>Config: remote rename origin upstream
    Git->>Config: remote.upstream.pushurl=no_push
    Git->>Config: remote add origin(personal)
    Git->>Official: fetch upstream main
    Git->>Personal: fetch origin main develop
```

### 首次初始化检查

写操作前先验证身份和现场：

```bash
env -u GITHUB_TOKEN gh api user --jq .login
env -u GITHUB_TOKEN gh repo view cooker-code/hermes-agent \
  --json nameWithOwner,isFork,parent,defaultBranchRef,hasIssuesEnabled
git branch --show-current
git rev-parse HEAD
git remote -v
git status --porcelain=v1 -uall
```

本机存在两类 GitHub 凭据：

- 环境注入的 `GITHUB_TOKEN` 可能只有只读权限。
- 钥匙串中的 `cooker-code` 登录具备个人仓库 `repo` 权限。

个人仓库写操作统一使用 `env -u GITHUB_TOKEN gh ...`，并在写入前验证 `gh api user` 仍返回 `cooker-code`。不得输出完整 token。

同步个人 `main`：

```bash
env -u GITHUB_TOKEN gh repo sync cooker-code/hermes-agent --branch main
```

约束：

- 不使用 `--force`。
- 同步前确认 personal main 对 official main 是纯 behind、`ahead_by=0`。
- 同步后 official/personal main SHA 必须一致。
- 不在有二开提交的 main 上执行该命令。

建立 `develop`：

1. 查询 personal main SHA。
2. 查询 `refs/heads/develop`。
3. 不存在时在 personal main SHA 创建。
4. 已存在且 SHA 不同则停止，不能覆盖。
5. 将个人默认分支设为 `develop`。

启用 Issues 和默认分支：

```bash
env -u GITHUB_TOKEN gh repo edit cooker-code/hermes-agent \
  --default-branch develop \
  --enable-issues
```

### 本地 Remote 迁移

迁移前记录 branch、HEAD、status 路径数和 status hash。Remote 操作不应改变任何工作区路径。

```bash
git remote rename origin upstream
git remote set-url --push upstream no_push
git remote add origin https://github.com/cooker-code/hermes-agent.git
git config remote.pushDefault origin

git -c http.version=HTTP/1.1 fetch --no-tags upstream main
git -c http.version=HTTP/1.1 fetch --no-tags origin main develop
```

目标验证：

```bash
git remote get-url origin
git remote get-url --push origin
git remote get-url upstream
git remote get-url --push upstream
git config --get remote.pushDefault
```

期望：

```text
origin fetch/push  -> https://github.com/cooker-code/hermes-agent.git
upstream fetch     -> https://github.com/NousResearch/hermes-agent.git
upstream push      -> no_push
default push       -> origin
```

`no_push` 是故意的无效 push URL，使 `git push upstream ...` 在本地失败。不要为了“看起来正常”把它改回官方 URL。

### Issue 判定

每个非简单二开在建分支前完成以下判断：

```mermaid
flowchart TD
    A["基于最新 upstream/main 复现"] --> B["搜索官方 Issue / PR / commit"]
    B --> C{"分类"}
    C -->|官方已实现| D["停止开发或制定二开淘汰计划"]
    C -->|重复 Issue / PR| E["个人 Issue 引用官方记录"]
    C -->|upstream bug| E
    C -->|upstream feature gap| E
    C -->|二开专属需求| E
    C -->|无法复现| F["记录证据，不创建功能 PR"]
    E --> G["创建/更新个人 Issue"]
    G --> H{"用户是否明确要求 Trellis"}
    H -->|是| T["创建或关联 Trellis task"]
    H -->|否| N["trellis: none，直接进入功能分支"]
```

| 分类 | 含义 | 后续 |
|---|---|---|
| `implemented_upstream` | 官方当前 main 已实现 | 停止二开或删除旧补丁 |
| `duplicate` | 官方已有 Issue/PR | 个人 Issue 引用，不重复向官方写入 |
| `upstream_bug` | 官方 main 可复现缺陷 | 个人实现；是否报官方 Issue 需单独授权 |
| `upstream_feature_gap` | 官方缺少通用能力 | 个人实现并记录未来替代条件 |
| `second_development` | 仅个人场景需要 | 个人仓库维护，不主张进入官方 |
| `cannot_reproduce` | 当前 main 无法复现 | 不进入功能 PR |

官方检索：

```bash
env -u GITHUB_TOKEN gh issue list \
  --repo NousResearch/hermes-agent \
  --state all \
  --search "<错误信息、类名或功能关键词>"

env -u GITHUB_TOKEN gh pr list \
  --repo NousResearch/hermes-agent \
  --state all \
  --search "<错误信息、类名或功能关键词>"
```

也可以使用 GitHub 插件做只读 Issue/PR 搜索。当前插件未获个人 Fork 写权限，个人 Issue/PR 写入使用 `gh` keyring 登录。

个人 Issue 至少记录：

- 分类。
- upstream main SHA 和复现结果。
- 官方 Issue/PR/commit 检索结果。
- 用户目标、非目标、验收标准。
- Trellis 使用状态：默认 `none`；只有用户明确要求时记录 task 路径。
- 目标分支。
- 风险、回滚和官方替代条件。

### 功能 PR 主线

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Issue as 个人 Issue
    participant Task as Trellis task（显式启用时）
    participant Branch as feature/*
    participant Local as 本地实验/测试
    participant Spec as Trellis Spec
    participant CI as GitHub Actions
    participant PR as PR → develop

    Dev->>Issue: 确认分类、基线和验收
    alt 用户明确要求 Trellis
        Issue->>Task: 建立可验证任务
        Task->>Branch: 从最新 develop 创建
    else 默认不使用 Trellis
        Issue->>Branch: 从最新 develop 创建
    end
    Branch->>Local: 实现并运行真实实验
    Local-->>Branch: 功能可用、回归通过
    Branch->>Spec: 更新设计、链路和图表
    Spec-->>Branch: Spec impact gate 通过
    Branch->>CI: push 到个人 origin
    CI-->>Branch: required checks 全绿
    Branch->>PR: 创建功能完整 PR
    PR-->>Issue: 关联并回填合并结果
```

PR 必须同时满足：

- 一个 PR 对应一个可说明的完整功能。
- 基于最新 `develop`，并记录 upstream main SHA。
- upstream Issue/PR/commit 判定完成。
- 本地真实实验可用。
- 针对性测试、必要回归、lint/typecheck 通过。
- 架构、契约、配置、存储或链路变化已更新正确 Spec 和图。
- PR diff 不含其他任务的脏文件。
- 风险、兼容、迁移、回滚和未验证项已写清。
- 仅创建个人仓库 PR；不自动合并。

### 日常同步官方代码：用户视角

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Up as upstream/main
    participant Main as origin/main
    participant Sync as sync/upstream-YYYYMMDD
    participant CI as 个人 CI
    participant Develop as origin/develop

    Dev->>Up: fetch 最新官方代码
    Dev->>Main: 无 force 同步官方镜像
    Main-->>Dev: main 与 upstream 一致
    Dev->>Sync: 从最新 develop 创建同步分支
    Sync->>Up: 合并 upstream/main
    Sync->>CI: 运行冲突修复、测试、Spec impact
    CI-->>Dev: checks 全绿
    Dev->>Develop: 创建个人 sync PR
    Develop-->>Dev: 合并后保留二开历史
```

### 日常同步官方代码：方法调用视角

```mermaid
sequenceDiagram
    autonumber
    participant Git as git
    participant Up as upstream
    participant Origin as origin
    participant Worktree as clean worktree
    participant GH as gh

    Git->>Up: fetch --no-tags upstream main
    GH->>Origin: repo sync cooker-code/hermes-agent --branch main
    Git->>Origin: fetch origin main develop
    Git->>Worktree: switch develop + pull --ff-only
    Git->>Worktree: switch -c sync/upstream-YYYYMMDD
    Git->>Worktree: merge --no-ff upstream/main
    Worktree->>Worktree: resolve + tests + Spec impact
    Git->>Origin: push sync branch
    GH->>Origin: pr create --base develop
```

不要在有未提交文件的主 checkout 中合并 upstream。使用干净 worktree 或干净分支完成同步 PR。

### 同步命令模板

```bash
git -c http.version=HTTP/1.1 fetch --no-tags upstream main
env -u GITHUB_TOKEN gh repo sync cooker-code/hermes-agent --branch main
git -c http.version=HTTP/1.1 fetch --no-tags origin main develop

git switch develop
git pull --ff-only origin develop
git switch -c sync/upstream-YYYYMMDD
git merge --no-ff upstream/main
```

发生冲突后：

1. 按功能域确认 owner 和 canonical 行为。
2. 先读官方改动意图和相关 Issue/PR。
3. 重新应用仍有必要的二开契约。
4. 更新受影响 Spec 与图。
5. 运行对应 package 的真实测试。
6. 以个人 sync PR 合入 `develop`。

## 4. Validation & Error Matrix

| 失败 | 处理 |
|---|---|
| Fork main 不是纯 behind | 停止；不得使用 `--force` |
| personal/official main 同步后 SHA 不同 | 停止并核查 Fork network |
| `develop` 已存在且历史不同 | 不移动 ref，先审计已有分支 |
| remote 配错 | 按迁移前快照恢复 `.git/config` |
| 误建个人 Issue | 关闭并写明原因，不删除审计轨迹 |
| upstream merge 冲突 | 保留 sync 分支，禁止直接污染 develop |
| 官方已实现二开能力 | 建立淘汰任务，删除补丁和对应 Spec 差异 |
| CI/Spec gate 未通过 | 不创建或不合并 PR |

## 5. Good / Base / Bad Cases

| Case | 输入状态 | 预期行为 |
|---|---|---|
| Good：首次初始化 | personal main 纯 behind，`develop` 不存在，身份为 `cooker-code` | 无 force 同步 main；在同 SHA 创建 develop；启用 Issues；验证后继续 |
| Good：日常功能 | upstream 判定、个人 Issue、实验、测试和 Spec 全部完成；Trellis 仅在显式要求时存在 | 从 `develop` 创建单功能分支，只向个人 Fork 创建 PR |
| Base：无 Spec 影响 | 纯机械变更，不改变架构、契约、配置、存储、生命周期或数据流 | PR 写 `spec-impact: none` 和可复核理由，不制造空洞 Spec diff |
| Base：官方已有记录 | 官方已有同类 Issue/PR，但仍需个人补丁 | 个人 Issue 引用官方记录；未经授权不向官方写入 |
| Bad：个人 main 有 ahead commit | Fork main 不是官方纯镜像 | 停止 sync，禁止 `--force`，先审计并迁出二开提交 |
| Bad：脏 checkout 同步 | 当前分支存在 WIP 或未提交文件 | 不 merge/rebase/stash；改用干净 worktree 或干净分支 |
| Bad：凭据被覆盖 | 环境 `GITHUB_TOKEN` 返回 403 或身份不符 | 停止；取消该环境变量后重新验证 keyring 身份，不盲目重试 |

## 6. Tests Required

```bash
git remote -v
git remote get-url --push upstream
git rev-parse upstream/main origin/main origin/develop
env -u GITHUB_TOKEN gh repo view cooker-code/hermes-agent \
  --json defaultBranchRef,hasIssuesEnabled,parent
env -u GITHUB_TOKEN gh issue list --repo cooker-code/hermes-agent
```

必须确认：

- `origin` 只指向个人仓库。
- `upstream` fetch 指向官方、push 为 `no_push`。
- `remote.pushDefault` 是 `origin`，未显式指定 remote 的 push 也不会落到官方。
- personal `main` 与 official `main` 一致。
- `develop` 是个人默认分支。
- Issues 已启用。
- 当前本地 WIP branch/HEAD/status 没被 remote 操作改变。

断言点：

- 三个 baseline ref 的 SHA 必须逐字一致，不能只比较 commit 日期。
- `git push --dry-run upstream ...` 必须因 `no_push` 非零退出。
- `gh repo view` 必须同时断言 parent、default branch 和 Issues 状态。
- `gh issue view` 必须断言仓库、分类、upstream SHA、Trellis 使用状态和验收标准；启用时再断言 task 路径。
- Spec Markdown 必须无占位、无断链；每个 Mermaid 代码块必须通过项目锁定版本的 `mermaid.parse()`。
- remote-only 操作前后必须比较 branch、HEAD、porcelain 路径清单或其 hash。

## 7. Wrong vs Correct

错误做法：

```bash
git remote add upstream https://github.com/NousResearch/hermes-agent.git
git push upstream feature/my-change
git switch main
git merge feature/my-change
```

问题：官方 remote 仍可写，且二开提交污染镜像 `main`，后续无法安全执行 Fork sync。

正确做法：

```bash
git remote set-url --push upstream no_push
git config remote.pushDefault origin
git switch develop
git switch -c feature/my-change
git push -u origin feature/my-change
env -u GITHUB_TOKEN gh pr create \
  --repo cooker-code/hermes-agent \
  --base develop \
  --head feature/my-change
```

## 8. Spec 更新触发

以下变化必须同步本页和相关图：

- 官方或个人仓库地址变化。
- remote 名称/职责变化。
- main/develop/feature/sync 分支策略变化。
- Issue 分类或字段变化。
- PR base、准入条件、CI required check 变化。
- upstream 同步、冲突处理或回滚流程变化。
- GitHub 凭据优先级或写操作工具变化。

纯 GitHub 页面样式变化、命令输出文案变化且不影响行为时，可以记录 `spec-impact: none` 及理由。
