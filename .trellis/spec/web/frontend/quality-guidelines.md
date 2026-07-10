# 质量与验证

## 验证命令

- `npm run typecheck --workspace web`
- `npm test --workspace web`
- `npm run build --workspace web`

## 质量规则

Dashboard 改动至少跑相关 `web/src/lib/*.test.ts`；涉及 PTY/chat 不要绕过 `hermes_cli/pty_bridge.py` 契约。

- 修改 UI 交互要补对应测试或至少跑已有相邻测试。
- 修改 public contract 后同时检查所有 consumer。
- 不写变化检测测试；测试行为关系和不变量。
- 构建失败优先修根因，不跳过 lint/typecheck。

## 提交前检查

1. 搜索还有没有旧字段、旧路由、旧文案引用。
2. 跑 package 级 typecheck/test。
3. 对视觉或交互改动，用实际页面验证关键路径。
