# Bootstrap Installer

Bootstrap Installer 是 Tauri 2/Rust 原生进程与 React WebView。React 呈现安装/更新状态，Rust 管单次运行、脚本解析、子进程、取消、日志和 Desktop 交接。

```mermaid
flowchart LR
    User["用户"] --> UI["React routes"]
    UI --> Store["nanostores"]
    Store -->|"Tauri invoke/event"| Rust["Tauri Rust commands"]
    Rust --> State["Arc<AppState>"]
    Rust --> Resolver["install_script::resolve"]
    Resolver --> Scripts["install.sh / install.ps1"]
    Scripts --> Runtime["Hermes install root"]
    Rust --> Logs["bootstrap-installer.log"]
    Rust --> Desktop["Hermes Desktop"]
```

## 阅读顺序

1. [前端](./frontend.md)
2. [Rust 后端](./backend.md)
3. [安装与更新时序](./flows.md)

## 边界

- React 不直接执行 shell，也不决定 install manifest。
- Rust 是 bootstrap 运行态 owner；install/update script 执行实际 stage。
- 用户配置目录与 install root 是不同概念，不能混写。
- bundled script 分支尚未实现；不能在文档中写成当前可用来源。

## 技术栈与验证

- React 19、TypeScript 6、Vite 8、nanostores、Tailwind 4。
- Tauri 2、Rust、Tokio、Serde、Reqwest rustls、tracing。
- `npm run --prefix apps/bootstrap-installer typecheck`
- `npm run --prefix apps/bootstrap-installer build`
- `cargo test --manifest-path apps/bootstrap-installer/src-tauri/Cargo.toml`

当前 CI 只纳入 TypeScript typecheck，没有自动执行 Cargo test/build；这是验证缺口，不应写成已覆盖。

