# 组件规范

## 本地组件模式

`App` 组合 gateway provider、layout、composer、transcript、status。新增 UI 优先放 `src/components/`，不要把状态机塞进组件。

## 组件职责

- 组件负责渲染和本地交互，不拥有远端协议细节。
- 复杂数据转换先放 lib/helper，再把组件输入变成小而稳定的 props。
- 按现有设计系统使用按钮、输入、选择器、对话框和 tooltip；不要临时手写一套控件。
- 紧凑工具界面不要做营销式 hero 或嵌套 card。

## 参考文件

- `ui-tui/src/app.tsx`
- `ui-tui/src/gatewayClient.ts`
- `ui-tui/src/app/useMainApp.ts`
- `ui-tui/src/app/createGatewayEventHandler.ts`

## 反模式

- 组件直接解析任意 JSON payload。
- 组件里同时处理请求、缓存、路由和渲染。
- 为一个页面复制已有 UI primitive，而不是扩展现有组件。
