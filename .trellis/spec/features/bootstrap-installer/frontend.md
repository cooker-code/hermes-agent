# Bootstrap Installer 前端

`apps/bootstrap-installer/src/main.tsx` 渲染 `App`。没有 React Router；`$route`、`$bootstrap`、`$mode` 等 nanostores 是 UI 单一状态源。

```mermaid
stateDiagram-v2
    [*] --> welcome
    welcome --> progress: start_bootstrap
    progress --> success: complete event
    progress --> failure: failed event
    progress --> welcome: cancel 后重置
    failure --> progress: retry
    success --> [*]: launch Desktop / close
```

## 初始化与事件契约

`store.initialize()` 调用 `get_log_path`、`get_hermes_home`、`get_mode`，然后监听单一 Tauri event `bootstrap`。Payload 以 discriminator 区分：

| 类型 | 前端作用 |
|---|---|
| `manifest` | 建立 stage 列表和安装信息 |
| `stage` | 更新 running/succeeded/skipped/failed |
| `log` | 追加可见日志，最多保留 2000 行 |
| `complete` | 跳转 success |
| `failed` | 保存错误并跳转 failure |

动作包括 `start_bootstrap`、`start_update`、`cancel_bootstrap`、`launch_hermes_desktop`、`open_log_dir`。

## UI 与恢复边界

- UI 总状态：`idle/running/completed/failed`；stage 状态独立。
- Rust 暴露 `get_bootstrap_status` 供刷新恢复，但当前 TS 初始化主链未调用；这是存在的接口，不是已经完成的 UI 恢复能力。
- failure 页面可以 retry/open logs；取消必须等待 Rust kill 当前 stage 子进程后再进入稳定状态。
- Update mode mount 后自动 `start_update`，普通 install mode 不自动跳过 welcome，macOS fast path 除外。

