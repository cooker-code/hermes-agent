# 目录结构

## 目录 owner

Hermes 自定义 Ink runtime。它处理终端布局、输入事件、ANSI、宽字符、鼠标、焦点和渲染优化。

关键目录和文件：

- `ui-tui/packages/hermes-ink/src/ink/components/`
- `ui-tui/packages/hermes-ink/src/ink/events/`
- `ui-tui/packages/hermes-ink/src/ink/layout/`
- `ui-tui/packages/hermes-ink/src/ink/termio/`
- `ui-tui/packages/hermes-ink/src/ink/*.test.ts`

## 放置规则

- 页面、路由、overlay 放在 package 自己的 app/page 目录。
- 可复用 UI primitive 放在 package 的 shared component 目录，不跨包复制。
- 纯 helper 放 `lib` 或 package-local utility 目录。
- 测试与被测文件相邻或放该包既有 test 目录，遵循现有命名。

## 避免

- 不要为了复用把 package-specific UI 放进 `@hermes/shared`。
- 不要新增与现有 route/store/lib 平行但职责重叠的目录。
- 不要从另一个 workspace 的内部 `src/...` 深路径 import。跨包只走公开 export。
