# @hermes/shared 规范

## 范围

TypeScript transport library，被 desktop 与 web 共用。它不拥有 UI，也不拥有 Python backend 行为。

## 开发前检查

1. 先读本 index 和相关专题文件。
2. 确认改动所属目录，不要把 package-local 逻辑放进 shared 或 root。
3. 优先复用现有组件、store、hook、API wrapper。
4. 按本包命令做最小验证。

## 关键文件

- `apps/shared/src/json-rpc-gateway.ts`
- `apps/shared/src/websocket-url.ts`
- `apps/shared/src/index.ts`

## 规范索引

| 文件 | 内容 |
|---|---|
| [directory-structure](./directory-structure.md) | 目录边界和文件放置 |
| [component-guidelines](./component-guidelines.md) | 组件组织与 UI 规则 |
| [state-management](./state-management.md) | 状态 owner 和数据流 |
| [hook-guidelines](./hook-guidelines.md) | hook、副作用、cleanup |
| [type-safety](./type-safety.md) | TypeScript contract 和 payload 收窄 |
| [quality-guidelines](./quality-guidelines.md) | 测试、lint、build 验证 |
