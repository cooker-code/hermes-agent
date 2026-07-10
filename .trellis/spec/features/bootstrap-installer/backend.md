# Bootstrap Installer Rust 后端

`apps/bootstrap-installer/src-tauri/src/main.rs` 调用 `hermes_bootstrap_lib::run()`。`lib.rs` 注册 Tauri commands，并用 `Arc<AppState>` 中的 `Mutex<Option<BootstrapHandle>>` 保证同一 installer 只有一个安装任务。

## 安装状态与落盘

| 数据 | 位置/owner |
|---|---|
| Bootstrap running/completed/install_root/last_error | Rust `AppState` |
| 用户 Hermes home | `HERMES_HOME`，否则 Windows `%LOCALAPPDATA%/hermes`、macOS/Linux `~/.hermes` |
| installer 日志 | `<hermes-home>/logs/bootstrap-installer.log` |
| script cache | `<hermes-home>/bootstrap-cache/` |
| 稳定 update helper | `hermes-setup` / `hermes-setup.exe` |
| update in-progress | install root `.hermes-update-in-progress` RAII marker |

## Script 解析

```mermaid
flowchart TD
    Start["install_script::resolve()"] --> Dev{"HERMES_SETUP_DEV_REPO_ROOT?"}
    Dev -->|是| Local["使用本地 install 脚本"]
    Dev -->|否| Cache{"指定 ref 的 cache 健康?"}
    Cache -->|是| Cached["使用 cache"]
    Cache -->|否| Ref{"commit/branch 合法?"}
    Ref -->|是| Download["从官方 raw 下载并缓存"]
    Ref -->|否| Error["返回明确错误"]
    Download --> Check{"HTTP/内容校验通过?"}
    Check -->|是| Ready["返回脚本"]
    Check -->|否| Error
```

bundled 分支虽然有结构但尚未实现。self-copy 到稳定 helper 失败只 warning，不让完成的安装变失败。

## Update 规则

- `UPDATE_RUNNING` 防止同进程重入；重复请求重发 manifest。
- RAII marker 在所有退出路径清理。
- 等待旧 Desktop 释放后运行 `hermes update --yes --gateway --force --branch <pin>`；除并发 exit=2 外失败重试一次。
- 必要时运行 `hermes desktop --build-only` 并进行平台安装/重启。
- macOS bare Install 且 marker/Desktop 存在时走 fast path；`--repair/--reinstall` 强制进入 UI。Windows/Linux 不走此 fast path。

## 失败边界

非法 ref、下载失败、manifest 解析失败、未知 JSON、stage `ok=false`、非零退出和取消都会终止并发出 failed。cancel 使用 mpsc，并 kill 当前 stage 子进程。

