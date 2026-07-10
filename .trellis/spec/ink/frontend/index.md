# @hermes/ink 规范

## 范围

Hermes 自定义 Ink runtime。它处理终端布局、输入事件、ANSI、宽字符、鼠标、焦点和渲染优化。

## 开发前检查

1. 先读本 index 和相关专题文件。
2. 确认改动所属目录，不要把 package-local 逻辑放进 shared 或 root。
3. 优先复用现有组件、store、hook、API wrapper。
4. 按本包命令做最小验证。

## 关键文件

- `ui-tui/packages/hermes-ink/src/ink/components/`
- `ui-tui/packages/hermes-ink/src/ink/events/`
- `ui-tui/packages/hermes-ink/src/ink/layout/`
- `ui-tui/packages/hermes-ink/src/ink/termio/`
- `ui-tui/packages/hermes-ink/src/ink/*.test.ts`

## 规范索引

| 文件 | 内容 |
|---|---|
| [directory-structure](./directory-structure.md) | 目录边界和文件放置 |
| [component-guidelines](./component-guidelines.md) | 组件组织与 UI 规则 |
| [state-management](./state-management.md) | 状态 owner 和数据流 |
| [hook-guidelines](./hook-guidelines.md) | hook、副作用、cleanup |
| [type-safety](./type-safety.md) | TypeScript contract 和 payload 收窄 |
| [quality-guidelines](./quality-guidelines.md) | 测试、lint、build 验证 |
