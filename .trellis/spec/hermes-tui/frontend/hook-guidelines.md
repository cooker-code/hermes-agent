# Hook 与副作用

## Hook 边界

输入、提交、session lifecycle、config sync 分别由 `useInputHandlers`、`useSubmission`、`useSessionLifecycle`、`useConfigSync` 拥有。

## 副作用规则

- 一个 hook 只拥有一个窄职责：输入、提交、订阅、路由、计时器或远端请求。
- 所有事件监听、timer、WebSocket、process subscription 都必须 cleanup。
- 高频事件先进入 reducer/store，避免每个组件重复订阅底层事件。
- async handler 在 JSX 中用明确的 `void save()` / `void run()` 形式。

## 避免

- 新增 monolithic hook，把路由、网络、状态、渲染条件全塞进去。
- 在 hook 里 import 组件形成循环。
- 忽略 stale closure；长生命周期 listener 读 store/current ref。
