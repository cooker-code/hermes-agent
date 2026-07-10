# 固化全项目架构、功能与技术栈 Spec：技术设计

## 1. 设计状态

- 状态：规划评审前。
- 父任务：`07-10-project-architecture-functional-spec`。
- 实施模型：父任务负责需求、全局设计、子任务地图和最终集成；一个已归档 GitHub 基线子任务加九个功能 Spec 子任务拥有独立可验收交付物。
- 事实来源：真实源码、manifest、测试、当前 Spec、GitNexus 结构查询和 GitHub/remote 现场；项目文档只作为辅助证据。

## 2. 设计目标

1. 让读者从全局导航出发，在两级以内找到任一主要功能的设计、实现入口、运行链路和验证方式。
2. 把后端、前端、原生层和共享协议明确分开，同时展示跨层关系。
3. 图优先表达模块、类、进程、状态、数据所有权和调用顺序；文字负责边界、例外、证据和维护规则。
4. 让代码变化与 Spec 之间形成可执行的语义同步契约。
5. 建立适用于个人二开的 GitHub Fork、upstream、Issue、功能分支和 PR 闭环。

## 3. 非目标

- 不把 Spec 做成逐文件 API reference。
- 不逐个解释同构 provider/platform/plugin/skill；说明协议、注册方式、代表实现和定位入口。
- 不在本任务中重构产品源码以迎合文档结构。
- 不向官方仓库执行写操作。
- 不把格式化、注释或无契约变化的内部改动强迫成无意义 Spec 文本 diff。

## 4. Spec 信息架构

```mermaid
flowchart TD
    GI["guides/index.md<br/>全项目入口"] --> PA["project-architecture.md<br/>系统与进程"]
    GI --> FM["functional-map.md<br/>功能域地图"]
    GI --> TS["technology-stack.md<br/>后端/前端/原生/共享"]
    GI --> RT["runtime-surfaces-and-transports.md<br/>入口与跨进程链路"]
    GI --> GOV["spec-governance.md<br/>更新门禁"]
    GI --> GH["github-fork-workflow.md<br/>Issue/PR/upstream"]
    GI --> PI["package/layer index"]

    PI --> PY["hermes-python/backend"]
    PI --> DESK["hermes/frontend + backend"]
    PI --> INST["bootstrap-installer/frontend + backend"]
    PI --> SH["shared/transport"]
    PI --> TUI["hermes-tui/frontend"]
    PI --> INK["ink/frontend"]
    PI --> WEB["web/frontend"]
    PI --> SITE["website/frontend"]
```

### 4.1 全局 guides

| 文件 | 职责 |
|---|---|
| `guides/index.md` | 全项目导航、阅读顺序、开发前与质量检查入口 |
| `project-architecture.md` | 系统上下文、进程/容器、package 依赖、核心窄腰 |
| `functional-map.md` | 功能域、owner、入口、存储、下游消费者、包级链接 |
| `technology-stack.md` | 后端、前端、原生、共享、构建与测试技术栈 |
| `runtime-surfaces-and-transports.md` | CLI、Gateway、TUI、Dashboard、Desktop、ACP 的跨进程传输 |
| `spec-governance.md` | Spec impact 语义、更新触发、豁免、检查器和评审规则 |
| `github-fork-workflow.md` | official upstream、personal origin、Issue、branch、PR、sync 与回滚 |
| 既有 thinking guides | 保留跨层和复用思考，不与架构事实重复 |

### 4.2 目标 package/layer

| Package | 目标 layer | 调整 |
|---|---|---|
| `hermes-python` | `backend` | 按功能域扩充，专项场景下沉 `scenarios/` |
| `hermes` | `frontend`、`backend` | Renderer 与 Electron Main/Preload 分离 |
| `bootstrap-installer` | `frontend`、`backend` | React WebView 与 Tauri/Rust 分离 |
| `shared` | `transport` | 合并并删除不适用的 frontend/backend 模板 |
| `hermes-tui` | `frontend` | 聚焦 GatewayClient、store、event、UI 与 input |
| `ink` | `frontend` | 聚焦 terminal runtime，而非普通组件规范 |
| `web` | `frontend` | 管理面、PTY chat、auth/profile 与 plugin runtime |
| `website` | `frontend` | 新增 Docusaurus/MDX/Mermaid/i18n/build/deploy 规范 |

## 5. 单篇功能 Spec 契约

每篇功能 Spec 按需要包含以下章节；不适用的章节删除，不保留空标题：

1. 职责、边界与非目标。
2. 用户入口、进程入口和核心源码入口。
3. 技术栈与运行时依赖。
4. 核心类、接口、模块或组件关系图。
5. canonical 状态、配置、存储和数据所有权。
6. 用户视角与方法调用视角时序；存在状态机时补状态图。
7. fallback、错误、兼容、权限和资源清理。
8. 扩展点与代表实现。
9. 源码、配置、测试和可靠验证命令。
10. “哪些代码变化必须同步本页”的影响说明。

代码路径到 Spec 的 canonical 映射只保存在 `spec-impact.toml`，页面内写人类可读影响说明，避免维护两份机器规则。

## 6. 图表设计

### 6.1 选图规则

| 要表达的问题 | Mermaid 类型 | 强制场景 |
|---|---|---|
| 系统、package、模块、进程依赖 | `flowchart` | 全局和每个复杂 package |
| 类、接口、继承、组合 | `classDiagram` | Agent、Provider、Plugin、Gateway、Transport、Ink 等真实类型关系 |
| 调用顺序、并发、fallback、跨进程 | `sequenceDiagram` | UI/API/RPC/worker/cron/tool 等运行链路 |
| 生命周期与连接状态 | `stateDiagram-v2` | session、WebSocket、task、install、terminal state |
| 数据表与关系 | `erDiagram` | Session、Kanban 等数据库结构 |

### 6.2 图表质量约束

- 节点使用中文职责说明，代码符号、endpoint、协议和配置键保留真实名称。
- 时序图的 participant 必须能映射到真实进程、类或方法；使用 `alt/opt/loop/par` 前先验证代码确有该行为。
- 图旁列出代表源码和测试，不让图成为无证据的架构想象。
- 结构未变化时不为过门禁随意重画；结构变化时必须同步图和文字。
- 最终检查同时验证 fence 完整性与 Mermaid parser 语法。

### 6.3 计划中的核心图

- 全局：系统上下文、进程图、package 依赖、技术栈、统一入口数据流。
- 后端：AIAgent、Provider、Plugin、Gateway、Cron 类图；Session/Kanban ER；CLI/Gateway/Tool/Cron/Kanban/ACP 时序。
- Desktop：Main/Preload/Renderer/Backend 组件图；共享 client 继承；启动、prompt、多 profile 时序。
- Installer：React/Rust/script 组件图；安装、更新、fast path 时序。
- Shared：JSON-RPC 类图、连接状态、request/event 与 OAuth ticket 时序。
- TUI/Ink：双 transport、event/store/UI、渲染类图、frame 与输入时序、terminal 状态。
- Web/Website：route/plugin、auth/profile、PTY 三通道、plugin loading、docs build/deploy。

## 7. Spec impact 门禁

```mermaid
flowchart TD
    D["代码或配置 diff"] --> C["check_spec_sync.py 分类"]
    C --> M["spec-impact.toml 匹配功能域"]
    M --> A{"是否影响长期设计/契约?"}
    A -->|是| S["更新正确域 Spec + 相关图"]
    A -->|否| N["spec-impact: none + 非空理由"]
    S --> V["索引/链接/孤儿/占位/Mermaid 检查"]
    N --> V
    V --> R{"全部通过?"}
    R -->|否| X["阻断提交或 PR"]
    R -->|是| P["进入 PR 评审"]
```

### 7.1 `spec-impact.toml`

每个 area 至少包含：

```toml
[[area]]
name = "agent-core"
paths = ["run_agent.py", "model_tools.py", "toolsets.py", "agent/**"]
specs = [".trellis/spec/hermes-python/backend/agent-core-and-conversation-loop.md"]
```

规则：

- 同一 diff 可触发多个 area，必须逐域满足。
- 修改错误域 Spec 不算通过。
- 纯测试/格式/生成文件通过显式规则进入 no-op 判断。
- 未映射的产品源码路径报错，要求补 area，不静默放过。

### 7.2 检查器

`scripts/ci/check_spec_sync.py` 使用 Python 3.11 标准库（`tomllib`、`fnmatch/pathlib`），支持：

- `--base <sha> --head <sha>`：CI/PR diff。
- `--staged`：本地提交前快速反馈。
- `--all`：全量结构验证。
- `--pr-event <path>`：读取 PR body/labels，验证 no-op 理由和受控豁免。

结构检查：索引链接、相对链接、索引可达、孤儿文件、占位符、未闭合 Mermaid fence、机器映射指向不存在文件。Mermaid 语法通过 Node helper 调用仓库已锁定的 `mermaid` 依赖；不在线下载未固定版本。

### 7.3 流程接入

- `.trellis/workflow.md`：Phase 1 记录预期 Spec impact；Phase 3.3 执行检查器；Phase 3.4 仅在通过后提交。
- `trellis-check` / `trellis-update-spec`：引用同一 canonical guide 和脚本，不复制规则。
- PR template：Issue、upstream SHA、Spec impact、图表、验证、风险、回滚和淘汰条件。
- CI：`spec-contract` 加入 `all-checks-pass.needs`。

## 8. GitHub 二开模型

```mermaid
flowchart LR
    U["NousResearch/hermes-agent<br/>upstream/main"] -->|只读 fetch| OM["cooker-code/hermes-agent<br/>origin/main 官方镜像"]
    OM -->|初始化/同步| OD["origin/develop<br/>个人默认分支"]
    OD --> F["feature/*"]
    F -->|个人 PR + CI| OD
    OD -->|定期 sync PR| OD
```

### 8.1 Remote 与分支

| 名称 | URL/角色 | 写入策略 |
|---|---|---|
| `upstream` | `NousResearch/hermes-agent` | fetch only；配置无效 pushurl 防误推 |
| `origin` | `cooker-code/hermes-agent` | 唯一 push remote |
| `origin/main` | 官方镜像 | 只用无 force 的 `gh repo sync`/fast-forward |
| `origin/develop` | 二开集成 | 个人默认分支，功能必须经 PR |
| `feature/*` | 单一 Issue/task | 本地验证和 Spec gate 后提个人 PR |

初始化 `develop` 从执行时最新 `upstream/main` 创建。当前分支的 5 个净新增提交保留原位，后续作为独立功能完成 rebase、验证和 PR，不污染基线。

### 8.2 Issue 到 PR

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Up as 官方 upstream
    participant Issue as 个人 GitHub Issue
    participant Task as Trellis task
    participant Branch as feature/*
    participant CI as 个人仓库 CI
    participant PR as PR → develop

    Dev->>Up: 基于最新 main 复现并搜索 Issue/PR/commit
    alt 已实现、重复或无法复现
        Up-->>Dev: 给出证据
        Dev-->>Issue: 记录停止或淘汰结论
    else upstream bug / feature gap / 二开专属
        Dev->>Issue: 记录分类、基线和验收标准
        Issue->>Task: 关联 Trellis task
        Task->>Branch: 创建单功能分支
        Branch->>Branch: 实现 + 本地实验 + 测试 + Spec
        Branch->>CI: push 到个人仓库
        CI-->>Branch: checks 通过
        Branch->>PR: 创建个人 PR
        PR-->>Issue: 合并并回填结果/淘汰条件
    end
```

个人仓库启用 Issues，并将 `develop` 设为默认分支，使 Issue/PR templates 从二开基线生效。官方写操作不在自动流程内。

## 9. 子任务与依赖

```mermaid
flowchart TD
    A["1. github-fork-upstream-baseline"] --> B["2. global-architecture-spec"]
    B --> C["3. agent-core-runtime-functional-spec"]
    B --> D["4. kanban-functional-spec"]
    B --> E["5. gateway-platform-functional-spec"]
    B --> F["6. desktop-functional-spec"]
    B --> G["7. bootstrap-installer-functional-spec"]
    B --> H["8. tui-ink-functional-spec"]
    B --> I["9. web-dashboard-functional-spec"]
    B --> J["10. website-functional-spec"]
    C --> K["父任务最终跨模块验收"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

- 子任务 1 建立安全写入目标和个人协作面。
- 子任务 2 固定功能优先的全局信息架构，并承载 Shared transport 与机器治理契约。
- 子任务 3-10 按真实功能 ownership 完成 Agent Core、Kanban、Gateway 和各用户运行面；Web Dashboard 与 Website 独立交付。
- 各功能任务负责自己的源码证据与图表，父任务负责跨模块事实抽查和最终 diff 验收。
- 父任务最后只做跨子任务验收、剩余风险审计和归档，不重复包级实现。

## 10. 兼容与迁移

1. 现有 Spec 先分类为保留、合并、重写、下沉场景、删除模板；删除前将唯一知识迁入新位置。
2. 现有未跟踪 Spec 不是可随意丢弃的模板；逐文件读后再决定去留。
3. `data-storage-and-kanban.md`、`AGENTS.md` 与多个任务文件已有他人/用户改动，只做增量合并。
4. 删除/重命名 Spec 时同步所有 index、task context 和 `spec-impact.toml` 引用。
5. package layer 迁移完成后执行 `get_context.py --mode packages`，确认 session-start 能发现新入口。

## 11. 风险与回滚

| 风险 | 预防 | 回滚 |
|---|---|---|
| 覆盖现有 61+ 脏文件 | 每个子任务开始前记录 status；只编辑 owned paths | 恢复本任务自己的 patch，不操作用户文件 |
| Spec 事实漂移 | 源码+测试双证据；易变值链接 manifest | 回退具体错误页，不回退整个 spec tree |
| 图多但无信息 | 真实符号、边界、异常分支、源码证据 | 删除无增益图，保留文字契约 |
| 门禁误报 | area 测试矩阵、明确 no-op、输出触发原因 | 临时禁用 CI job，保留本地检查并修 mapping |
| remote 配错或误推官方 | 先记录 URL，upstream pushurl 设为无效值 | 恢复原 remote 配置；所有官方操作保持只读 |
| Fork main 同步破坏历史 | 只允许 fast-forward，不使用 `--force` | 同步前记录个人 main SHA，异常时停止并人工恢复 |
| develop 基线混入旧提交 | 从最新 upstream/main 创建 | 删除未使用的 develop ref 后按正确 SHA 重建 |

## 12. 完成定义

- 已归档基线任务和九个功能子任务各自通过验收。
- 全局导航覆盖所有主要 package/layer，前后端技术栈清晰分离。
- 关键结构、类、状态、ER 和时序均有可解析图表与源码证据。
- Spec impact 本地检查、测试和 CI 全绿。
- 个人 Fork、Issue、main/develop/feature、upstream sync 和个人 PR 工作流已验证。
- 父任务最终 review 确认无模板占位、无孤儿、无事实冲突、无无关文件进入提交。
