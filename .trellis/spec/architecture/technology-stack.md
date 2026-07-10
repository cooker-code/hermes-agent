# 技术栈

技术栈按运行职责区分，不能只写“项目用了 Python 和 React”。

```mermaid
flowchart LR
    subgraph Backend["后端与运行时"]
        Py["Python 3.11-3.13"]
        FastAPI["FastAPI / Uvicorn"]
        SQLite["SQLite"]
        Providers["OpenAI-compatible / Codex app-server / provider plugins"]
    end
    subgraph Frontend["前端"]
        React["React 19 + TypeScript"]
        Nano["nanostores"]
        Query["TanStack Query"]
        Xterm["xterm.js"]
        Ink["Ink / custom @hermes/ink"]
    end
    subgraph Native["原生与交付"]
        Electron["Electron"]
        Tauri["Tauri 2 / Rust"]
        Docusaurus["Docusaurus 3 / MDX"]
    end
    subgraph Transport["传输"]
        RPC["JSON-RPC"]
        WS["WebSocket"]
        REST["REST"]
        PTY["PTY"]
        Stdio["stdio"]
    end
```

## 后端

| 技术 | 用途 | 证据 |
|---|---|---|
| Python `>=3.11,<3.14` | Agent、CLI、Gateway、调度、Web API | `pyproject.toml` |
| FastAPI/Uvicorn | Dashboard/headless serve、plugin API | `hermes_cli/web_server.py`、`pyproject.toml` web extra |
| SQLite | session、Kanban、局部本地状态 | `hermes_state.py`、`hermes_cli/kanban_db.py` |
| Rich/prompt_toolkit | classic CLI 展示与输入 | `cli.py`、`agent/display.py` |
| Provider/transport abstraction | Chat Completions、Responses、Codex app-server 等 | `agent/transports/`、`agent/providers/` |

## 前端

| 运行面 | 技术 | 状态与测试 |
|---|---|---|
| Desktop | Electron、React 19、TypeScript、nanostores、TanStack Query、assistant-ui | Vitest、node:test、`npm run typecheck` |
| Web Dashboard | Vite、React 19、TypeScript、xterm.js、`@hermes/shared` | Vitest、ESLint、typecheck |
| TUI | React 19、Ink 6、nanostores、自研 `@hermes/ink` | Vitest、ESLint、typecheck |
| Installer UI | Vite、React 19、nanostores、Tauri API | typecheck、Vite/Tauri build |

## 原生与文档

- Electron Main 负责本地 backend 子进程、窗口、IPC 与系统能力；Preload 暴露受控桥，Renderer 不直接获得 Node 权限。
- Bootstrap Installer 使用 Tauri 2 和 Rust 执行安装/更新/进程能力，React 仅呈现状态并发命令。
- Website 使用 Docusaurus 3、MDX、Mermaid theme 和本地搜索，`prebuild.mjs` 生成构建输入。

## 依赖选择规则

- 核心 Python 依赖受所有运行面共同承担；新能力优先放 CLI/skill/plugin/MCP 边缘。
- 共享前端传输只进入 `apps/shared`；UI 和业务状态留在 consumer。
- 行为配置进入 `config.yaml`，`.env` 仅保存密钥。
- 技术栈或主要依赖升级时更新本页、受影响功能 Spec 和代表构建/测试命令。
