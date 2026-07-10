# 固化全项目架构、功能与技术栈 Spec：实施计划

## 0. 执行原则

- 本文件按子任务顺序执行；父任务规划获批不等于直接修改产品或外部仓库。
- 每个复杂子任务启动前补齐其 `design.md`、`implement.md`，然后单独 `task.py start`。
- Codex inline 模式由主会话直接实施和检查，不分派 implement/check 子代理。
- 所有文件修改使用增量 patch，保留当前工作区的无关改动。
- 所有 GitHub 写操作只作用于 `cooker-code/hermes-agent`；官方仓库只读。

## 1. 基线保护与任务地图

- [ ] 保存 `git status --porcelain`、当前分支、HEAD、remote URL、官方/个人 main SHA 到子任务 research。
- [ ] 验证当前功能分支相对最新官方 main 的真实 ahead/behind 和 merge base。
- [ ] 确认父任务 children、每个 child PRD、依赖顺序和 owned paths。
- [ ] 运行 `task.py validate`，确保 parent/child 结构有效。
- [ ] 不清理、不 stash、不 reset 现有未提交文件。

## 2. 子任务 1：个人 Fork 与 upstream 基线

任务：`07-10-github-fork-upstream-baseline`

- [ ] 补齐 child design/implement，列出每一个外部写操作和回滚 SHA。
- [ ] 用 GitHub API/CLI 再次确认个人 Fork parent、Issues、默认分支和 main 差距。
- [ ] 将官方 remote 重命名为 `upstream`，新增个人 `origin`，把 upstream pushurl 设置为无效目标。
- [ ] 执行 `git fetch upstream main` 与 `git fetch origin main`，核对 URL/refs。
- [ ] 无 `--force` 执行 `gh repo sync cooker-code/hermes-agent --branch main`。
- [ ] 从执行时最新 `upstream/main` 创建并推送 `develop`，将其设为个人默认分支。
- [ ] 启用个人 Issues；创建当前父任务的个人 Issue，分类为“二开专属需求”。
- [ ] 视 GitHub 能力配置 develop 禁止 force push、优先 PR 合入；required check 在首个 CI job 可见后设置。
- [ ] 编写并验证 `hermes-python/governance/github-fork-workflow.md` 的可执行契约、图、命令和恢复步骤，并保留 `guides/github-fork-workflow.md` 短入口。
- [ ] 验证当前原功能分支、5 个净新增提交和未提交文件仍完整。

验证：

```bash
git remote -v
git remote get-url --push upstream
gh repo view cooker-code/hermes-agent --json defaultBranchRef,hasIssuesEnabled,parent
gh api repos/NousResearch/hermes-agent/compare/main...cooker-code:main
git status --porcelain
```

回滚点：同步前个人 main SHA、本地 `.git/config` remote 段、develop 创建前状态。

## 3. 子任务 2：全局导航与架构图

任务：`07-10-global-architecture-spec`

- [ ] 更新 `.trellis/config.yaml`，加入 website package 和目标 spec layers。
- [ ] 重写 `guides/index.md` 为全项目入口，保留 thinking guides。
- [ ] 创建 `project-architecture.md`、`functional-map.md`、`technology-stack.md`、`runtime-surfaces-and-transports.md`。
- [ ] 基于真实入口绘制系统、进程、package、技术栈和跨面数据流图。
- [ ] 为每个全局结论添加源码/manifest/测试证据。
- [ ] 运行 packages context，确认导航可注入。

验证：

```bash
python3 ./.trellis/scripts/get_context.py --mode packages
rg -n '^```mermaid' .trellis/spec/guides
```

## 4. 子任务 3：Python 后端功能 Spec

任务：`07-10-python-backend-functional-spec`

- [ ] 逐页分类现有 backend Spec：保留、合并、重写、场景下沉、删除模板。
- [ ] 建立后端 index 与功能域文件集。
- [ ] 核验 AIAgent/init/loop、provider transport、tool/plugin/gateway/RPC/cron/Kanban 等真实入口。
- [ ] 写职责、数据 owner、fallback、扩展点、错误和验证规则。
- [ ] 绘制类图、ER 图和关键双视角时序图。
- [ ] 将现有 profile/adapter/Kanban 场景知识迁移到正确专题，保留有效证据。
- [ ] 执行代表 Python 测试和结构检查。

重点风险文件：`data-storage-and-kanban.md` 已有未提交修改，只能增量合并。

## 5. 子任务 4：Desktop 前后端 Spec

任务：`07-10-desktop-functional-spec`

- [ ] 新增 `hermes/backend`，保留并重组 `hermes/frontend`。
- [ ] 核验 Electron Main/Preload/Renderer/Python backend 进程和安全边界。
- [ ] 覆盖 local/remote resolution、IPC REST、JSON-RPC chat、多 profile 和 session/window。
- [ ] 绘制组件、类、启动、prompt 和多 profile 时序图。
- [ ] 运行 Desktop typecheck、针对性 Vitest/node:test。

## 6. 子任务 5：Bootstrap Installer 前后端 Spec

任务：`07-10-bootstrap-installer-functional-spec`

- [ ] 新增 backend layer，重组 frontend layer。
- [ ] 核验 Tauri command、Rust state、manifest、script process、update 与 fast path。
- [ ] 绘制组件、事件关系、安装/更新/fast path 时序图。
- [ ] 运行前端 typecheck、Rust tests 和可行的 build 检查。

## 7. 子任务 6：Shared Transport Spec

任务：`07-10-shared-transport-spec`

- [ ] 将旧 frontend/backend 有效内容合并到 `shared/transport`。
- [ ] 记录 JsonRpcGatewayClient、pending/event/state/error 和 WebSocket/OAuth 合同。
- [ ] 绘制继承类图、连接状态和 request/event/OAuth 时序图。
- [ ] 更新 Desktop/Web 链接与相关 consumer 测试证据。
- [ ] 删除旧模板前验证所有唯一知识已迁移。

## 8. 子任务 7：TUI 与 Ink Spec

任务：`07-10-tui-ink-functional-spec`

- [ ] 核验 TUI spawn/attach、启动缓冲、store、event mapping、prompt/slash。
- [ ] 核验 Ink reconciler/layout/screen/diff/TTY/input/backpressure/selection 不变量。
- [ ] 绘制双 transport、GatewayClient、event flow、render class、frame/input sequence 和 terminal state。
- [ ] 运行 TUI typecheck、Vitest 和 Ink 代表回归测试。

## 9. 子任务 8：Web Dashboard Spec

任务：`07-10-web-dashboard-functional-spec`

- [ ] 核验 Web routes、REST auth/profile、PTY/sidecar/events、plugin loader。
- [ ] 绘制 Web 组件、数据流、三通道 chat 和 plugin loading 图。
- [ ] 运行 Web typecheck、针对性测试和可行的 build 检查。

## 10. 子任务 9：Website 文档站 Spec

任务：`07-10-website-functional-spec`

- [ ] 新建 Website package/layer，核验 Docusaurus/MDX/Mermaid/i18n/prebuild/deploy。
- [ ] 绘制内容/生成物依赖图和 Website prebuild/build/deploy 时序。
- [ ] 运行 Website typecheck、diagram lint；评估成本后执行 build。

## 11. 子任务 10：Spec 治理门禁

任务：`07-10-spec-governance-integration-gate`

- [ ] 创建 `guides/spec-governance.md` 和 `.trellis/spec/spec-impact.toml`。
- [ ] 实现 `scripts/ci/check_spec_sync.py` 与 Mermaid Node helper。
- [ ] 编写 `tests/ci/test_check_spec_sync.py`，覆盖正确域、错误域、多域、no-op、断链、孤儿和非法 Mermaid。
- [ ] 更新 `.trellis/workflow.md` Phase 1/3.3/3.4、`trellis-check`、`trellis-update-spec` 和必要的 AGENTS canonical link。
- [ ] 更新个人二开 Issue/PR template，包含 upstream baseline、Issue 分类、Spec impact、图表、验证、风险、回滚和淘汰条件。
- [ ] 在 `.github/workflows/ci.yml` 增加 `spec-contract` 并纳入聚合 gate。
- [ ] 对全部 Spec 执行索引、链接、孤儿、占位、Mermaid 和路径映射自动检查。

测试矩阵：

1. 架构源码变更且无正确域 Spec → fail。
2. 只改错误域 Spec → fail。
3. 多域只满足一域 → fail。
4. 正确域 Spec + 合法图 → pass。
5. 纯测试/格式变更 + 非空 no-op 理由 → pass。
6. no-op 无理由或任意 Spec 标点 diff → fail。
7. 断链、孤儿、占位、未闭合/非法 Mermaid → fail。

## 12. 父任务最终集成

- [ ] 十个 child 均达到各自验收标准；依赖顺序和 PR/commit 可追踪。
- [ ] 父任务执行跨层一致性 review，不重新实现包级内容。
- [ ] `find .trellis/spec` 文件集与所有 index 完全一致。
- [ ] `git ls-files '.trellis/spec/**'` 确认所有共享 Spec 已纳入版本控制。
- [ ] `git diff --check`、Spec contract、Mermaid parser、针对性测试和必要构建全部通过。
- [ ] 检查实际 PR diff 只包含本任务交付物，列出未纳入的无关脏文件。
- [ ] 生成个人仓库功能 PR；PR base 为 `develop`，关联个人 Issue 和父/子 Trellis task。
- [ ] PR CI 全绿后再报告可合并；不自动合并，除非用户另行授权。

## 12. 规划评审门

在用户确认 `prd.md`、`design.md`、`implement.md` 前：

- 不运行 `task.py start`。
- 不改 remote、不启用 Issues、不创建外部 Issue/branch/PR。
- 不修改 Spec 正文、CI、workflow、AGENTS 或产品源码。

用户确认后，先启动子任务 1，而不是启动父任务。
