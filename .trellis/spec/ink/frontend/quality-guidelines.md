# 质量与验证

## 验证命令

- `npm run build --workspace @hermes/ink`
- `npm test --workspace ui-tui`

## 质量规则

任何布局、宽字符、selection、mouse、cursor 改动都要补专门 regression test。

- 修改 UI 交互要补对应测试或至少跑已有相邻测试。
- 修改 public contract 后同时检查所有 consumer。
- 不写变化检测测试；测试行为关系和不变量。
- 构建失败优先修根因，不跳过 lint/typecheck。

## 提交前检查

1. 搜索还有没有旧字段、旧路由、旧文案引用。
2. 跑 package 级 typecheck/test。
3. 对视觉或交互改动，用实际页面验证关键路径。
