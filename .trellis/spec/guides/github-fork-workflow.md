# GitHub Fork 二开与 PR 思考指南

> 本页只负责提醒“开始前要判断什么”。可执行命令、字段契约、错误矩阵、测试断言和完整时序见 [GitHub Fork 二开与 PR 工作流 Spec](../hermes-python/governance/github-fork-workflow.md)。

```mermaid
flowchart LR
    U["upstream/main<br/>官方只读基线"] --> M["origin/main<br/>官方镜像"]
    M --> D["origin/develop<br/>二开集成"]
    I["个人 Issue<br/>Trellis 默认关闭"] --> F["feature/*"]
    D --> F
    F -->|"实验 + 测试 + Spec + CI"| P["个人 PR → develop"]
```

## 建分支前

- [ ] 已基于最新 `upstream/main` 复现或确认需求。
- [ ] 已搜索官方 Issue、PR、commit，并分类为已实现、重复、官方缺陷、官方能力缺口、二开专属或无法复现。
- [ ] 已创建/关联个人 Issue；只有用户明确要求时才创建/关联 Trellis task，且不主动询问。
- [ ] 分支从最新 `develop` 创建，且只包含一个完整功能。

## 提交 PR 前

- [ ] 本地真实实验可用，针对性测试和必要回归通过。
- [ ] 已完成 Spec impact；设计或契约变化同步了正确 Spec 和图。
- [ ] diff 不含其他任务的脏文件。
- [ ] PR 目标明确为 `cooker-code/hermes-agent:develop`。
- [ ] 风险、兼容、迁移、回滚和未验证项已写清。

## 同步官方代码前

- [ ] `upstream` fetch 指向官方，push 为 `no_push`。
- [ ] `origin` 和 `remote.pushDefault` 都指向个人仓库。
- [ ] 个人 `main` 仍是官方纯镜像，没有二开 ahead commit。
- [ ] 使用干净 worktree 或干净同步分支，不在当前 WIP checkout 中 merge/rebase。
- [ ] 冲突解决后重新执行测试、Spec impact 和个人 sync PR。
