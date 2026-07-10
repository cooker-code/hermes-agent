# 数据库规范

`@hermes/shared` 不拥有数据库。不要在该包里加入 IndexedDB、localStorage 或 SQLite 逻辑。

持久化位置：

- Desktop renderer state：`apps/desktop/src/store/` 或 Electron main 管理的文件/IPC。
- Dashboard state：Python backend 或 page-level React state。
- Python backend DB：`hermes_state.py`、`hermes_cli/*_db.py`。
