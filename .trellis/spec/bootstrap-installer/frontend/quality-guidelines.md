# 质量与验证

## 验证命令

- `npm run build --workspace apps/bootstrap-installer`
- `npm run typecheck --workspace apps/bootstrap-installer`

## 质量规则

安装器改动要同时验证成功、失败、进度三个路由，并保留 Windows 安装脚本的错误展示。

- 修改 UI 交互要补对应测试或至少跑已有相邻测试。
- 修改 public contract 后同时检查所有 consumer。
- 不写变化检测测试；测试行为关系和不变量。
- 构建失败优先修根因，不跳过 lint/typecheck。

## 提交前检查

1. 搜索还有没有旧字段、旧路由、旧文案引用。
2. 跑 package 级 typecheck/test。
3. 对视觉或交互改动，用实际页面验证关键路径。
