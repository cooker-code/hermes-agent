# Implementation Plan

## Execution Model

- 九个子任务围绕人的功能阅读路径并行研究，主会话统一写入、交叉链接和验收。
- 每个子任务只拥有 `.trellis/spec/features/<module>/`；全局任务拥有根导航、`architecture/`、`engineering/` 和检查脚本。
- 旧 package/layer Spec 作为工程参考，不再充当主要阅读入口；有价值内容迁移后保留反向链接。

## Child Tasks

1. `07-10-global-architecture-spec`：根导航、功能地图、全局架构、技术栈、Shared transport、Spec governance。
2. `07-10-agent-core-runtime-functional-spec`：Agent loop、模型、状态、扩展、Goal/Cron。
3. `07-10-kanban-functional-spec`：Dashboard、API、DB、dispatcher、adapter。
4. `07-10-gateway-platform-functional-spec`：平台接入、Gateway、session、delivery。
5. `07-10-desktop-functional-spec`：Renderer、Main/Preload、shared client、Python backend。
6. `07-10-bootstrap-installer-functional-spec`：React、Tauri/Rust、安装更新流程。
7. `07-10-tui-ink-functional-spec`：Ink UI、tui_gateway、双 transport、终端 runtime。
8. `07-10-web-dashboard-functional-spec`：管理 UI、Python API、PTY/WS/REST、plugin。
9. `07-10-website-functional-spec`：Docusaurus 内容、生成、构建、发布。

## Ordered Work

- [x] 并行研究各模块的入口、owner、前后端边界、状态、协议、错误和测试。
- [x] 先落根 `index.md` 与 `features/index.md`，固定统一阅读模板。
- [x] 分模块写功能 Spec，每个模块至少包含结构图和关键时序图。
- [x] 写全局 architecture/engineering 文档，连接 Shared transport、八个功能模块与全局入口。
- [x] 执行源码路径、链接、占位、Mermaid、Git 跟踪和代表测试验证。
- [x] 每个子任务单独提交并 archive；父任务最后做跨模块一致性复核。

## Validation

```bash
python3 ./.trellis/scripts/get_context.py --mode packages
rg -n "TODO|TBD|placeholder|初始项目规范" .trellis/spec
python3 scripts/ci/check_spec_sync.py
git diff --check
```
