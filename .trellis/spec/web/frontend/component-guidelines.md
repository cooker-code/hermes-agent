# 组件规范

## 本地组件模式

页面放 `src/pages/`，共享展示组件放 `src/components/`，API/format/schedule 等纯逻辑放 `src/lib/`。plugin UI 走 `src/plugins/` registry。

## 组件职责

- 组件负责渲染和本地交互，不拥有远端协议细节。
- 复杂数据转换先放 lib/helper，再把组件输入变成小而稳定的 props。
- 按现有设计系统使用按钮、输入、选择器、对话框和 tooltip；不要临时手写一套控件。
- 紧凑工具界面不要做营销式 hero 或嵌套 card。

## 参考文件

- `web/src/App.tsx`
- `web/src/pages/`
- `web/src/components/`
- `web/src/lib/api.ts`

## 反模式

- 组件直接解析任意 JSON payload。
- 组件里同时处理请求、缓存、路由和渲染。
- 为一个页面复制已有 UI primitive，而不是扩展现有组件。
