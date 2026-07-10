# Spec 治理与 GitHub 二开流程研究

## 当前治理能力

| 能力 | 当前状态 | 限制 |
|---|---|---|
| 架构改动前后时序图 | `AGENTS.md` 已有双视角规则 | 当前为未提交改动；尚未链接到 Spec impact gate |
| Trellis Spec review | `.trellis/workflow.md` Phase 3.3 为 required | 允许 `nothing to update`，没有机器阻断 |
| Trellis check | `trellis-check` 询问是否需更新 Spec | 只有 yes/no 项，无路径映射和验证脚本 |
| Task lifecycle hooks | `.trellis/config.yaml` 支持 after hooks | hook 失败只 warning，不适合作为 hard gate |
| CI | `.github/workflows/ci.yml` 有聚合 gate | 尚无 Spec contract job |
| PR template | 有泛化 docs checklist | 缺 Spec impact、Issue 判定、upstream 基线和本地证据 |

## 推荐的语义硬门禁

每个代码变更都必须完成 Spec impact 判断，但不要求无意义地改字。

必须更新 Spec/图表的变化：

- 模块职责、依赖方向、进程边界或 owner。
- CLI/API/RPC/tool schema/public type 契约。
- canonical 配置、fallback、兼容字段和迁移逻辑。
- DB、文件、缓存和日志等持久化结构。
- UI→transport→service→storage 跨层数据流。
- gateway、cron、scheduler、worker、session 生命周期。
- 前后端技术栈、主要运行时和架构级依赖。

允许 `spec-impact: none` 但必须说明理由：

- 不改变契约的内部重构。
- 测试补充、注释、拼写、格式化。
- 不改变行为的性能优化。
- 普通 lockfile/patch 升级或生成文件。
- 不改变交互流程的纯视觉微调。

## 检查器设计证据

建议新增：

- `.trellis/spec/spec-impact.toml`：功能域、源码 glob、对应 Spec、豁免路径。
- `scripts/ci/check_spec_sync.py`：支持 base/head 与 staged 模式。
- `tests/ci/test_check_spec_sync.py`：覆盖正确域、错误域、多域、豁免、索引、链接、Mermaid fence。
- `.github/workflows/ci.yml`：新增 `spec-contract`，并纳入聚合必过 job。
- `.github/PULL_REQUEST_TEMPLATE.md`：新增 Issue 判定、Spec impact、图表、验证与 upstream 基线。

检查器必须输出“触发域 → 变化源码 → 应更新 Spec → 实际 Spec diff”，不能只报 `docs missing`；机器判断只负责结构与覆盖，语义正确性仍由 review 核验。

## GitHub 现场

| 项目 | 当前值 | 结论 |
|---|---|---|
| 官方仓库 | `NousResearch/hermes-agent` | 保留为只读 `upstream` |
| 个人 Fork | `cooker-code/hermes-agent`，parent 为官方仓库 | 仓库已存在，无需重新 fork |
| 本地 origin | fetch/push 都指向官方仓库 | 必须改为个人 Fork |
| 本地 upstream | 不存在 | 必须新增，并设置不可 push 的保护 |
| 个人 Fork Issues | `has_issues=false` | 经用户确认后启用 |
| 官方 Issues | 已启用 | 只搜索/引用；写官方 Issue 需单独授权 |
| 个人 Fork main | 严重落后官方 main | 先快进同步，再建立双基线 |
| 当前功能分支 | 前置快照为落后 110、领先 5；执行期复核为落后 164、领先 5；相对陈旧本地 main 曾显示 144 | behind 数是时点值；迁移时保护稳定的 5 个净新增提交和未提交现场 |

## 确认后的分支模型

```mermaid
flowchart LR
    U["upstream/main<br/>官方权威基线"] -->|fetch + fast-forward| OM["origin/main<br/>官方干净镜像"]
    OM -->|merge/rebase via sync PR| OD["origin/develop<br/>二开集成基线"]
    OD --> F["feature/*<br/>单一完整功能"]
    F -->|个人仓库 PR| OD
```

- `main` 不接收二开提交，保证随时能与官方比较和快进。
- `develop` 保存二开能力；官方更新通过独立 sync 分支/PR 合入，冲突和回归证据可审计。
- `feature/*` 只承载一个完整功能，PR base 固定为 `develop`。
- 官方 remote 只 fetch；所有 push、Issue 和 PR 写入必须显式指向 `cooker-code/hermes-agent`。
- 初始化时从最新官方 `main` 创建 `develop`，不把当前 5 个二开提交直接塞入基线；它们继续留在原分支，按完整功能完成 rebase、验证和 PR 后再合入。

## Issue 判定与交付闭环

```mermaid
flowchart TD
    A["基于最新 upstream 复现"] --> B["搜索官方 Issue / PR / commit"]
    B --> C{"分类"}
    C -->|已实现或重复| D["停止二开或制定淘汰计划"]
    C -->|upstream bug / feature gap| E["个人 Issue 引用官方记录或检索结论"]
    C -->|二开专属| E
    C -->|无法复现| F["记录证据，不创建功能 PR"]
    E --> G["Trellis task"]
    G --> H["feature/* 实现"]
    H --> I["本地实验 + 测试 + Spec gate"]
    I --> J["个人仓库 PR → develop"]
```

个人 Issue 至少记录：分类、upstream SHA、复现步骤、源码证据、官方 Issue/PR 检索结果、Trellis task、验收标准、目标分支和未来淘汰条件。

## PR 准入

以下条件全部满足后才创建 PR：

1. 当前 upstream 基线已记录，问题在该基线复现或需求边界已说明。
2. 官方 Issue/PR/commit 检索完成，错误前提与 intentional design 已排除。
3. 功能实现完整，没有把关键步骤留成“后续再补”。
4. 本地真实实验可用，针对性测试、必要回归、静态检查通过。
5. Spec、图表、索引和路径映射同步；Spec contract 通过。
6. PR diff 只包含当前 Issue/task，目标为个人 `develop`。
7. 风险、兼容、迁移、回滚、未验证项和 upstream 淘汰条件已写清。

## 外部写操作边界

- 规划阶段不修改 remote、不启用 Issues、不推送、不创建 Issue/PR。
- 实施阶段先展示个人仓库写操作清单；官方仓库永远不自动写入。
- 启用个人 Issues、同步个人 main、创建 develop、推送功能分支和创建个人 PR 均需在对应实施步骤完成前核对目标仓库。
