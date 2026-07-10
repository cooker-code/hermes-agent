# hermes-tui 前端规范

## 范围

Ink TUI 应用。TypeScript 负责终端渲染，Python `tui_gateway` 负责 agent、session、tools 与模型调用。

## 开发前检查

1. 先读本 index 和相关专题文件。
2. 确认改动所属目录，不要把 package-local 逻辑放进 shared 或 root。
3. 优先复用现有组件、store、hook、API wrapper。
4. 按本包命令做最小验证。

## 关键文件

- `ui-tui/src/app.tsx`
- `ui-tui/src/gatewayClient.ts`
- `ui-tui/src/app/useMainApp.ts`
- `ui-tui/src/app/createGatewayEventHandler.ts`
- `ui-tui/src/components/`
- `ui-tui/src/__tests__/`

## 规范索引

| 文件 | 内容 |
|---|---|
| [directory-structure](./directory-structure.md) | 目录边界和文件放置 |
| [component-guidelines](./component-guidelines.md) | 组件组织与 UI 规则 |
| [state-management](./state-management.md) | 状态 owner 和数据流 |
| [hook-guidelines](./hook-guidelines.md) | hook、副作用、cleanup |
| [type-safety](./type-safety.md) | TypeScript contract 和 payload 收窄 |
| [quality-guidelines](./quality-guidelines.md) | 测试、lint、build 验证 |
