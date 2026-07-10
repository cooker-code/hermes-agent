# 目录结构

## 目录 owner

TypeScript transport library，被 desktop 与 web 共用。它不拥有 UI，也不拥有 Python backend 行为。

关键目录和文件：

- `apps/shared/src/json-rpc-gateway.ts`
- `apps/shared/src/websocket-url.ts`
- `apps/shared/src/index.ts`

## 放置规则

- 页面、路由、overlay 放在 package 自己的 app/page 目录。
- 可复用 UI primitive 放在 package 的 shared component 目录，不跨包复制。
- 纯 helper 放 `lib` 或 package-local utility 目录。
- 测试与被测文件相邻或放该包既有 test 目录，遵循现有命名。

## 避免

- 不要为了复用把 package-specific UI 放进 `@hermes/shared`。
- 不要新增与现有 route/store/lib 平行但职责重叠的目录。
- 不要从另一个 workspace 的内部 `src/...` 深路径 import。跨包只走公开 export。
