# 实现 Spec 同步门禁并完成集成验证

## Goal

把“代码变化必须保持 Spec 同步”落成机器可执行的语义门禁；跨包事实抽查、最终 diff 和整体 PR 验收由父任务负责。

## Requirements

- 新增 canonical `spec-governance.md`、`spec-impact.toml`、检查脚本和测试。
- 检查源码路径→Spec 功能域映射、多域覆盖、合法 no-op 理由、索引可达、相对链接、孤儿文件、占位符、Mermaid fence 与语法。
- 将 `spec-contract` 纳入 GitHub CI 聚合 gate；更新 PR template、Issue template、Trellis Phase 3.3、check/update-spec 入口和必要的 AGENTS 链接。
- 门禁只判断机器可验证的路径映射、索引、链接、孤儿、占位符、Mermaid、no-op 理由和 Git 跟踪状态，不承担包级 Spec 内容重写。

## Acceptance Criteria

- [ ] 架构路径无对应 Spec diff 会失败，错误域 Spec 不能误过，多域必须逐域满足。
- [ ] 合法 `spec-impact: none` 有非空理由才可通过，不能用任意标点/时间戳欺骗门禁。
- [ ] 所有索引、链接和 Mermaid 图通过自动检查，孤儿和未跟踪共享 Spec 能被识别。
- [ ] CI job 纳入最终聚合状态，个人仓库 PR 模板包含 Issue、upstream、Spec、验证、风险与回滚。
- [ ] 门禁自身的脚本、测试、CI 和模板 diff 不含包级 Spec 重写或父任务人工验收内容。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
