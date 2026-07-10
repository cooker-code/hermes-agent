# 建立个人 Fork、upstream 与 PR 基线：实施计划

## 1. 前置检查

- [x] 确认 GitHub 登录账号为 `cooker-code`。
- [x] 记录本地 branch、HEAD、merge base、ahead/behind、remote 和完整 status 路径列表。
- [x] 记录 official main、personal main、personal default branch、Issues 状态。
- [x] 确认 personal Fork parent 是 `NousResearch/hermes-agent`。
- [x] 将快照写入 `research/preflight.md`，不记录 token。

## 2. 同步个人 main

- [x] 再次读取 official/personal main SHA。
- [x] 确认 personal main 对 official main 是纯 behind、没有 ahead 提交。
- [x] 执行 `gh repo sync cooker-code/hermes-agent --branch main`，禁止 `--force`。
- [x] 再次读取两边 SHA，必须完全一致。

失败处理：只要不是 fast-forward 或 SHA 不一致，立即停止；不使用 force。

## 3. 创建个人 develop

- [x] 查询 `refs/heads/develop`。
- [x] 不存在：在同步后的 personal main SHA 创建。
- [x] 已存在且同 SHA：复用。
- [x] 已存在但不同 SHA：停止并请求用户处理（本次未触发）。
- [x] 将个人默认分支设为 `develop`。
- [x] 验证 main/develop 初始 SHA 相同。

## 4. 启用个人 Issues

- [x] 执行 `gh repo edit cooker-code/hermes-agent --enable-issues`。
- [x] 验证 `has_issues=true`。
- [x] 创建父任务个人 Issue，正文包含分类、upstream SHA、Trellis task、范围、验收和官方只读边界。
- [x] 保存 Issue number/URL 到 parent/child `task.json.meta` 和 research。
- [x] 不创建官方 Issue。

## 5. 调整本地 remotes

- [x] `git remote rename origin upstream`。
- [x] `git remote set-url --push upstream no_push`。
- [x] `git remote add origin https://github.com/cooker-code/hermes-agent.git`。
- [x] `git config remote.pushDefault origin`，固定默认 push 到个人仓库。
- [x] 分别 fetch `upstream main` 与 `origin main develop`。
- [x] 验证 fetch URL、push URL、remote refs 和 `git remote -v`。
- [x] 验证当前 branch、HEAD、5 个净新增提交和 remote-only 操作前后的 status 未变化。

注意：不切换分支，不更新本地 `main`，不 merge/rebase 当前 checkout。

## 6. 编写工作流 Spec

- [x] 新增 `.trellis/spec/hermes-python/governance/github-fork-workflow.md` 可执行契约和 `.trellis/spec/guides/github-fork-workflow.md` 短指南。
- [x] 增量更新 `.trellis/spec/guides/index.md` 导航。
- [x] 包含 remote/branch 图、Issue/PR 流程、upstream sync 双视角时序、命令、准入和回滚。
- [x] 结论引用真实 remote/GitHub 状态，但不写易漂移 SHA 为永久规则。
- [x] 标明本页更新触发条件。

## 7. 验证

本地：

```bash
git branch --show-current
git rev-parse HEAD
git status --porcelain=v1 -uall
git remote -v
git remote get-url origin
git remote get-url --push origin
git remote get-url upstream
git remote get-url --push upstream
git rev-list --left-right --count upstream/main...HEAD
```

GitHub：

```bash
gh api user --jq .login
gh repo view cooker-code/hermes-agent --json defaultBranchRef,hasIssuesEnabled,parent
gh api repos/NousResearch/hermes-agent/branches/main --jq .commit.sha
gh api repos/cooker-code/hermes-agent/branches/main --jq .commit.sha
gh api repos/cooker-code/hermes-agent/branches/develop --jq .commit.sha
gh issue view --repo cooker-code/hermes-agent <issue-number>
```

文档：

```bash
git diff --check -- .trellis/spec/guides .trellis/spec/hermes-python/governance .trellis/tasks/07-10-github-fork-upstream-baseline
rg -n -i 'TBD|TODO: fill|placeholder' .trellis/spec/hermes-python/governance/github-fork-workflow.md
rg -n '^```mermaid' .trellis/spec/hermes-python/governance/github-fork-workflow.md
```

## 8. 质量门

- [x] 所有外部写入目标均为 `cooker-code/hermes-agent`。
- [x] official main 未发生任何写操作。
- [x] personal main 与 official main 一致。
- [x] develop 是个人默认分支且初始基线正确。
- [x] 当前原分支/HEAD 保持不变；remote-only 操作前后 status 相同，后续差异仅来自本任务 Spec/task 证据。
- [x] Issue 与 task metadata 双向可追踪。
- [x] 治理层 Spec 图表与现场一致，Markdown 无占位或断链；治理层 7 个加短指南 1 个 Mermaid 块全部解析通过。

## 9. 后续项

- develop required status checks 等 CI 名称在子任务 9 创建后再配置。
- 当前 5 个二开提交在独立任务中 rebase 到 develop，并经完整 PR 验证。
- 本子任务不创建或合并功能 PR。
