# 状态管理

## 状态 owner

页面级状态留在 page/component；跨页面状态用 context，例如 `ProfileProvider`、`PageHeaderProvider`、`SystemActions`。

## 数据流规则

- 多组件共享或跨距离读取的状态要有明确 owner。
- 组件渲染从 store/context/hook 订阅，不通过三层 props 传递共享状态。
- 后端返回的数据先在 API wrapper 或 store reducer 中规范化。
- 持久化逻辑靠近状态 owner，不散落在组件里。

## 避免

- 多个组件各自维护同一个远端字段的局部副本。
- 在渲染中执行异步副作用。
- 用 derived state 替代明确 source-of-truth。
