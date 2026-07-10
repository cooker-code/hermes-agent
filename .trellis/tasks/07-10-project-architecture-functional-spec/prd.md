# 固化全项目架构、功能与技术栈 Spec

## Goal

把 Hermes Agent 当前真实架构、主要功能、实现入口和关键运行链路沉淀到 `.trellis/spec/`，让后来者能够仅通过 Spec 快速回答：项目由哪些部分组成、每块功能如何设计、代码从哪里进入、状态如何流转、前后端分别采用什么技术栈，以及修改代码时需要同步更新哪些 Spec。

## User Value

- 用统一入口快速建立项目全貌，而不必先通读大型核心文件。
- 按前端、后端和共享协议分层理解技术选型与实现边界。
- 通过架构图、类图、组件图、数据流图和时序图理解静态结构与动态行为。
- 让 Spec 随代码持续演进，降低文档与实现长期漂移的风险。

## Confirmed Facts

- 仓库是多运行面、多包项目：Python 核心/网关/调度后端，Electron Desktop、Web Dashboard、Ink TUI、Bootstrap Installer 等前端，以及跨端共享包。
- `.trellis/spec/` 已按 package/layer 建有目录，但当前覆盖深度和导航一致性需要基于真实源码重新审计。
- 项目开发约束强调 prompt cache 稳定、core narrow waist、功能优先扩展在 CLI/skill/plugin/MCP 边缘，以及真实链路验证。
- 本次只沉淀源码和项目文档能证明的事实，不复制通用框架教程，也不留下模板占位内容。
- 当前工作区已有大量未提交修改；本任务必须避免覆盖或混入无关改动。
- 当前 `.trellis/spec/` 共约 2,390 行，但没有任何 Mermaid 图；后端内容相对具体，多个前端包仍保留高度相似的模板式目录、组件、Hook、状态与类型说明。
- `hermes-python/backend/index.md` 仍把自身描述成可复制给新项目的“Python 初始项目规范”，与本任务要求的 Hermes 项目事实库不一致。
- 当前 Trellis Phase 3.3 已要求每个任务执行 Spec impact review，但允许结论为“无内容可更新”，尚未形成用户要求的持续同步强约束。
- `AGENTS.md` 已存在架构改动的前后双视角时序图门禁，可以作为 Spec 图表和变更同步规则的上游约束，不能另起一套冲突规则。
- 当前 package 映射覆盖 Python、Bootstrap Installer、Desktop、Shared、TUI、Ink 和 Web；Docusaurus `website/` 以及部分辅助 Node/原生 sidecar 尚未进入 Trellis package/spec 导航。
- 后端现有 Spec 至少存在两类事实偏差：顶层 CLI 子命令与交互式 slash command 注册表边界混写；dashboard auth audit 实际写 JSONL 日志而非 SQLite。
- GitHub 账号 `cooker-code` 已存在个人 Fork `cooker-code/hermes-agent`，其 parent 是 `NousResearch/hermes-agent`；无需重新创建仓库。
- 当前本地 remote 角色与目标相反：`origin` 的 fetch/push 都指向官方 `NousResearch/hermes-agent`，且尚无 `upstream` remote。
- 个人 Fork 的 `main` 当前严重落后官方 `main`；本地 `main` 也不是最新官方基线。迁移 remote 前必须先保护当前功能分支和 61+ 个未提交路径，不能直接覆盖或强制切换。
- 前置快照时当前功能分支相对官方 `main` 为“落后 110、领先 5”；执行期官方继续前进，最终复核为“落后 164、领先 5”。behind 数随官方推进而变化，稳定的二开净新增量是 5 个提交；先前相对陈旧本地 `main` 看到的 144 个提交不是净新增量。
- 当前 GitHub 登录身份是 `cooker-code`；后续写操作必须显式限定到 `cooker-code/hermes-agent`。

## Confirmed Decisions

- Spec 的主要阅读入口按功能模块组织，而不是要求读者先理解 package 或前后端技术目录。每个功能模块内部再区分前端、后端、接入层、共享协议和验证。
- 九个功能子任务固定为：全局入口、Agent Core、Kanban、Gateway、Desktop、Bootstrap Installer、TUI、Web Dashboard、Website。Shared transport 与 Spec governance 作为跨模块工程契约并入全局任务和相关功能验收。
- 首轮采用“核心深描、扩展目录级覆盖”：核心运行时、一方 UI、共享协议和 Website 深度说明；providers、platforms、plugins、skills 说明扩展架构、注册协议、目录边界、代表实现与查找入口，不逐个复制同构实现。
- 图表是首选理解媒介。凡是模块关系、类/接口关系、调用顺序、状态迁移、数据所有权或进程边界能够通过图更快理解，都必须在对应 Spec 中配置 Mermaid 图，并配套源码证据和文字边界说明。
- 采用“语义硬门禁”：每次代码变更必须完成 Spec impact 判断；影响架构、契约、配置、存储、生命周期、跨层数据流或技术栈的变更必须更新对应 Spec 和图表；纯机械或无设计影响变更可以声明 `spec-impact: none`，但必须写明理由。
- Spec 同步不能只靠提示词：规划中需要设计源码路径到 Spec 的机器可读映射、可复用检查脚本和 CI 门禁；本地检查负责快速反馈，远端 CI 才是 PR 准入的权威门禁。
- 采用双基线分支模型：官方 `upstream/main` 是权威来源；个人 `origin/main` 保持为官方代码的干净镜像；个人 `origin/develop` 承载二开集成；短期 `feature/*` 分支完成本地验证和 Issue 判定后，通过个人仓库 PR 合入 `develop`。
- 日常同步顺序为：获取 `upstream/main` → 快进个人 `origin/main` → 将最新 `main` 合入/重放到 `develop` → 解决冲突并执行回归与 Spec impact 检查；禁止把二开提交直接混入镜像分支。
- 初始 `develop` 从最新官方 `main` 建立；当前 5 个二开提交继续保留在原功能分支，待单独完成 rebase、验证、Spec 同步和功能 PR 后再进入 `develop`，不整体污染新基线。
- 启用个人 Fork 的 Issues，并把个人 Issue 作为二开需求和问题的 canonical 跟踪入口。
- 非简单二开在创建 PR 前必须先基于最新 upstream 做复现与 Issue/PR 搜索：官方已有记录则在个人 Issue 中引用；官方没有记录则只创建个人 Issue；是否向官方新建 Issue 必须另行人工决定，不自动写官方仓库。
- 二开交付链路固定为：`Issue →（显式启用时使用 Trellis task）→ feature/* → 本地实验/测试 → Spec 与图表同步 → 个人仓库 PR → develop`。

## Requirements

### R1. 项目总览

- 提供全局 Spec 导航、系统边界、运行面、包归属和功能域地图。
- 对每个主要功能域说明职责、入口、核心实现、状态/存储、扩展点、错误与验证路径。

### R2. 技术类型分层

- 明确区分后端技术栈、前端技术栈和前后端共享协议/基础设施。
- 前端进一步区分 Electron Desktop、Web Dashboard、Ink TUI、Bootstrap Installer 等运行面。
- 后端进一步区分 agent core、模型/provider、tool/plugin/skill、gateway/platform、session/memory、cron、kanban、多代理、配置与持久化等功能域。

### R3. 图表化表达

- 使用 Mermaid 图表表达适合图形化呈现的关系。
- 至少覆盖：全局系统/容器图、package 依赖图、前后端进程图、核心模块依赖图、关键类或抽象关系图、数据所有权图、关键数据流图、状态图和关键运行时序图。
- 每个主要功能域或前端 package 至少包含与其真实复杂度匹配的结构图或流程图；存在跨进程、跨层或异步调用时必须补时序图。
- 用户视角时序图从可见入口到结果/失败；方法调用视角使用真实 endpoint、类、方法、配置读取、持久化和下游消费者。
- 图中文字以中文解释职责，代码符号、文件名、协议和配置键保留真实名称，避免抽象名称掩盖实现入口。
- 每张图必须配套文字说明、源码入口和边界，不以图替代可检索的实现说明。
- 不强行给没有类层级的模块伪造类图；按实际问题选择 `flowchart`、`classDiagram`、`sequenceDiagram`、`stateDiagram-v2` 或 `erDiagram`。

### R4. 源码证据

- 重要结论必须引用真实文件路径、符号、配置或测试。
- Spec 要标明推荐模式、已知反模式、修改影响面和可靠验证命令。
- 不把易漂移的数量、枚举快照或偶然实现细节写成稳定契约。

### R5. Spec 持续更新约束

- 固化“影响设计、职责、接口、数据流、配置、运行链路或技术栈的代码变更必须同步更新 Spec”的规则。
- 将 Spec 更新纳入 Trellis 开发流程和质量检查，能被后续任务明确发现与执行。
- 定义哪些变更必须更新 Spec、哪些仅实现细节变更可以不更新，以及如何验证导航与图表未漂移。

### R6. 工作区安全

- 只修改本任务明确拥有的 `.trellis/spec/`、任务规划文件及必要的项目内流程规则。
- 对已有未提交文件先识别归属；重叠文件需保留现有用户改动并做增量编辑。

### R7. 二次开发 GitHub 仓库模型

- 官方 Hermes Agent 仓库作为只读 `upstream` 保留，用于获取和合并官方新代码。
- 用户自己的 GitHub 仓库作为可写 `origin`，本地功能分支、推送和 PR 都只进入个人仓库，任何自动化不得向官方仓库推送。
- 文档必须说明首次迁移、remote 校验、日常同步、冲突处理、功能分支和 PR 合并后的基线维护流程。
- upstream 同步前后都要检查工作区、任务归属、测试和 Spec 影响，避免官方更新覆盖本地二开。
- `main` 必须保持可快进的官方镜像；`develop` 是个人二开的长期集成基线；功能 PR 默认使用 `feature/* → develop`。

### R8. Issue 判定与 PR 准入

- 在创建 PR 前执行 Issue 判定：确认问题是否能在当前 upstream 复现、是否属于缺陷/功能/二开差异、官方仓库是否已有相关 Issue/PR，以及本地修改是否仍有必要。
- PR 必须是功能完整的变更单元，包含需求边界、真实问题或动机、前后设计、实现、Spec/图表同步、验证证据、风险、兼容性和回滚说明。
- 只有本地实验可用、针对性测试通过、必要回归通过、Spec 门禁通过、与目标 upstream 基线无未处理冲突时，才允许进入 PR 创建步骤。
- PR 流程要保留官方 Issue/PR 引用和 upstream commit 基线，便于后续判断官方是否已实现同类能力以及是否可以删除二开补丁。
- 个人 Issue 必须记录分类结论（upstream bug、upstream feature gap、二开专属需求、重复/已实现、无法复现）、复现基线、源码证据、Trellis 使用状态、目标分支和验收标准。
- 不自动向官方仓库创建 Issue、推送分支或创建 PR；任何官方写操作必须获得单独明确授权。

## Out of Scope

- 不为追求文档完整而重构产品源码。
- 不复制 API 参考手册或逐文件生成低信号说明。
- 不承诺用 Spec 替代面向最终用户的网站文档、安装指南或发布说明。
- 不记录密钥、本机私有配置值或只对当前机器成立的瞬时状态。

## Acceptance Criteria

- [x] `.trellis/spec/index.md` 提供给人的功能总入口，并能在两级内导航到八个功能模块和全局架构/工程入口；package/layer 只作为技术参考入口。
- [x] 后端、前端、共享层技术栈分别成章，技术选择与真实 manifest/import/启动入口一致。
- [x] 主要功能域均有职责、设计边界、实现入口、数据/控制流、扩展点与验证方式说明。
- [x] Mermaid 图表覆盖全局架构、关键模块/类关系和关键运行时序，并能在 Markdown 渲染器中解析。
- [x] 每个主要功能域和前端 package 均有能快速建立心智模型的图；跨进程、跨层、异步和 fallback 路径没有仅靠长段文字描述。
- [x] 图表使用真实模块/符号/协议，且每张图附近列出对应源码和测试证据。
- [x] 每个重要结论至少有源码、测试、配置或项目文档证据；不存在模板占位、空标题或泛化教程。
- [x] Spec 索引与实际文件集一致，内部链接有效，前后端内容没有混写或重复冲突。
- [x] 项目内规则明确要求架构性代码变更同步更新 Spec，并提供可执行的检查清单。
- [x] 验证过程包含占位符扫描、链接/索引检查、Mermaid 代码块检查、变更范围检查和针对性测试/静态检查。
- [x] 现有无关未提交改动未被覆盖、删除或误纳入本任务。
- [x] Spec 中包含官方 `upstream`、个人 `origin`、功能分支、个人仓库 PR 和持续同步的 GitHub 工作流图与命令检查清单。
- [x] 分支规则明确区分 `main` 官方镜像、`develop` 二开集成和 `feature/*` 功能交付，并包含 upstream 更新传播与冲突处理时序图。
- [x] PR 准入规则能阻止“未复现、未判定 Issue、功能不完整、未做本地验证、未同步 Spec、未处理 upstream 冲突”的变更进入 PR。
- [x] 所有推送/建 PR 写操作明确限定在个人仓库；官方 upstream 只读且保留。
- [x] 个人 Fork 的 Issues 已启用，且 Spec 提供 Issue 判定模板、官方 Issue/PR 检索步骤和 `Issue → task → branch → PR` 流程图。

## Open Questions

- 无阻塞性产品问题；进入实现前需要评审 `design.md` 与 `implement.md` 中的文件边界、子任务顺序和写操作清单。

## Notes

- Keep `prd.md` focused on requirements, constraints, and acceptance criteria.
- Lightweight tasks can remain PRD-only.
- For complex tasks, add `design.md` for technical design and `implement.md` for execution planning before `task.py start`.
