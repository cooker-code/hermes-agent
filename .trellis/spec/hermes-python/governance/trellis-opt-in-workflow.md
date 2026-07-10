# Trellis 显式启用与 Hook 注入契约

## 1. Scope / Trigger

本规范约束项目内 Trellis 的启用边界和 Codex Hook 行为：

- 没有活动 task 时，Trellis 默认关闭，不创建 task，也不询问用户是否创建。
- 只有用户明确要求使用 Trellis 或创建 Trellis task，才进入 Phase 1。
- 已经绑定活动 task 时，Hook 继续注入状态，直到 task finish/archive。
- 修改 `.trellis/workflow.md`、`trellis-start`、`.codex/hooks/` 或 task 自动启用策略时必须更新本页。

## 2. Signatures

| 入口 | 契约 |
|---|---|
| `.codex/hooks.json` | `UserPromptSubmit` 调用 `.codex/hooks/inject-workflow-state.py` |
| `inject-workflow-state.py::main() -> int` | 无活动 task 时返回 `0` 且 stdout 为空；有活动 task 时输出 Hook JSON |
| `get_active_task(root, input) -> Optional[tuple]` | 返回 task id、status 和来源；无活动 task 返回 `None` |
| `.trellis/workflow.md[workflow-state:no_task]` | 记录 opt-in 规则，不再要求询问 task consent |
| `.agents/skills/trellis-start/SKILL.md` | 只在用户明确启用 Trellis 或恢复活动 task 时加载流程 |

## 3. Contracts

### 改动前：用户视角

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant Codex as Codex
    participant Hook as UserPromptSubmit Hook
    participant AI as 主会话

    User->>Codex: 提交普通开发请求
    Codex->>Hook: 触发每轮 Hook
    Hook-->>AI: 注入 no_task + 要求询问 consent
    AI-->>User: 是否创建 Trellis task？
    User-->>AI: 不需要
    AI-->>User: 才开始处理原请求
```

### 改动前：方法调用视角

```mermaid
sequenceDiagram
    autonumber
    participant Entry as main()
    participant Resolver as get_active_task()
    participant Workflow as load_breadcrumbs()
    participant Builder as build_breadcrumb()
    participant Stdout as Hook stdout

    Entry->>Resolver: resolve_active_task()
    Resolver-->>Entry: None
    Entry->>Workflow: 读取 workflow-state:no_task
    Workflow-->>Entry: consent 提示正文
    Entry->>Builder: build_breadcrumb(None, no_task)
    Builder-->>Entry: workflow-state JSON 内容
    Entry->>Stdout: 输出 additionalContext
```

### 改动后：用户视角

```mermaid
sequenceDiagram
    autonumber
    actor User as 用户
    participant Codex as Codex
    participant Hook as UserPromptSubmit Hook
    participant AI as 主会话
    participant Task as Trellis task

    User->>Codex: 提交请求
    Codex->>Hook: 触发每轮 Hook
    alt 没有活动 task
        Hook-->>Codex: 静默返回
        AI-->>User: 直接处理请求
    else 已有活动 task
        Hook-->>AI: 注入 task 状态和当前阶段
        AI-->>User: 按活动 task 继续执行
    end
    opt 用户明确要求 Trellis
        AI->>Task: 创建并进入 Phase 1
        Task-->>AI: 后续轮次成为活动 task
    end
```

### 改动后：方法调用视角

```mermaid
sequenceDiagram
    autonumber
    participant Entry as main()
    participant Resolver as get_active_task()
    participant Workflow as load_breadcrumbs()
    participant Builder as build_breadcrumb()
    participant Stdout as Hook stdout

    Entry->>Resolver: resolve_active_task()
    alt 无活动 task
        Resolver-->>Entry: None
        Entry-->>Entry: return 0
        Entry-->>Stdout: 不输出任何内容
    else 存在活动 task
        Resolver-->>Entry: task_id, status, source
        Entry->>Workflow: 读取对应 status block
        Entry->>Builder: build_breadcrumb(task_id, status)
        Builder-->>Entry: additionalContext
        Entry->>Stdout: 输出 Hook JSON
    end
```

核心不变量：Hook 不根据普通需求复杂度猜测是否需要 Trellis，也不解析关键词自动建 task。用户的明确指令是唯一启用入口；活动 task 是后续持续注入的唯一运行态依据。

## 4. Validation & Error Matrix

| 条件 | Hook 输出 | 主会话行为 |
|---|---|---|
| 无活动 task，普通请求 | stdout 为空，退出码 `0` | 直接处理，不询问 Trellis |
| 无活动 task，用户明确要求 Trellis | 首轮 Hook 仍静默 | 主会话按用户指令创建 task；后续轮次开始注入 |
| 活动 task 为 `planning` | 输出 planning breadcrumb | 留在规划阶段 |
| 活动 task 为 `in_progress` | 输出 implementation breadcrumb | 按当前执行模式继续 |
| 活动指针失效或 task.json 非法 | 不伪造 task 状态 | 通过现有 stale/error 路径诊断，不自动新建 task |

## 5. Good / Base / Bad Cases

- Good：用户说“修改 AGENTS.md”，没有提 Trellis；Hook 静默，直接修改。
- Good：用户说“为这个功能创建 Trellis task”；主会话创建 task，后续 Hook 注入状态。
- Base：会话已绑定活动 task；即使新消息没重复说 Trellis，也继续该 task。
- Bad：根据“改动看起来复杂”主动询问是否创建 task。
- Bad：Hook 在无活动 task 时仍注入 `trellis-bootstrap`，间接强制加载 Trellis。
- Bad：只改提示文案但保留 no-task 注入，继续消耗上下文并影响主会话。

## 6. Tests Required

```bash
printf '%s' '{"cwd":"<repo>"}' | python3 -X utf8 .codex/hooks/inject-workflow-state.py
python3 -m py_compile .codex/hooks/inject-workflow-state.py .codex/hooks/session-start.py
python3 ./.trellis/scripts/get_context.py --mode phase
```

断言：

- 当前无活动 task 时，Hook 命令退出码为 `0`，stdout 字节数为 `0`。
- 临时活动 task 场景仍返回合法 JSON，包含 `<workflow-state>` 和 task 状态。
- Phase Index、`workflow-state:no_task`、`trellis-start` 与 `AGENTS.md` 语义一致。
- 四张 Mermaid 时序图必须通过项目可用 Mermaid CLI/解析器验证。

## 7. Wrong vs Correct

错误：

```python
if task is None:
    print(build_breadcrumb(None, "no_task", templates))
```

正确：

```python
if task is None:
    return 0
```

显式 Trellis 请求由主会话处理；Hook 只负责持续注入已经存在的活动 task，不负责推销或猜测是否创建 task。
