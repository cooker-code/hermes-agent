# @hermes/bootstrap-installer 前端规范

## 范围

Tauri + React 安装器。它只负责用原生 UI 驱动 Hermes 安装脚本，不承载主应用聊天逻辑。

## 开发前检查

1. 先读本 index 和相关专题文件。
2. 确认改动所属目录，不要把 package-local 逻辑放进 shared 或 root。
3. 优先复用现有组件、store、hook、API wrapper。
4. 按本包命令做最小验证。

## 关键文件

- `apps/bootstrap-installer/src/app.tsx`
- `apps/bootstrap-installer/src/routes/welcome.tsx`
- `apps/bootstrap-installer/src/routes/progress.tsx`
- `apps/bootstrap-installer/src/routes/success.tsx`
- `apps/bootstrap-installer/src/routes/failure.tsx`
- `apps/bootstrap-installer/src/store.ts`
- `apps/bootstrap-installer/src/theme.ts`

## 规范索引

| 文件 | 内容 |
|---|---|
| [directory-structure](./directory-structure.md) | 目录边界和文件放置 |
| [component-guidelines](./component-guidelines.md) | 组件组织与 UI 规则 |
| [state-management](./state-management.md) | 状态 owner 和数据流 |
| [hook-guidelines](./hook-guidelines.md) | hook、副作用、cleanup |
| [type-safety](./type-safety.md) | TypeScript contract 和 payload 收窄 |
| [quality-guidelines](./quality-guidelines.md) | 测试、lint、build 验证 |
