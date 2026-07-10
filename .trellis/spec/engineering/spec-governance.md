# Spec 治理

## 强制规则

修改功能设计、接口、配置、canonical 状态、存储、进程生命周期、transport、兼容或错误分支时，代码和对应功能 Spec 必须在同一个功能 PR 中更新。`master/main` 保持与 `upstream` 一致，二开提交进入 `develop`；详细 Git 规则见 [GitHub 二开工作流](../hermes-python/governance/github-fork-workflow.md)。

```mermaid
flowchart LR
    Change["源码或配置变更"] --> Impact{"影响功能契约?"}
    Impact -->|是| Feature["更新对应功能 Spec"]
    Feature --> Diagram["更新架构/状态/时序图"]
    Diagram --> Verify["运行 Spec gate + 功能验证"]
    Impact -->|否| Reason["PR 写明 spec-impact: none 与理由"]
    Reason --> Verify
    Verify --> Review["人工核对语义和真实代码"]
```

## 人工必须核对的内容

机器只能验证结构，不能判断业务图是否真实。Review 至少回答：

1. 用户入口、明确非目标和模块所有者是否变化。
2. canonical 字段、兼容别名、读取优先级和 migration 是否说清。
3. 用户视角与方法调用视角时序是否使用真实 endpoint、方法和分支。
4. 失败、fallback、重试、取消、恢复和安全边界是否覆盖。
5. 代表测试是否走真实链路，而不是只验证 mock。

## 确定性门禁

`scripts/ci/check_spec_sync.py` 只检查可确定事实：

- 根入口可到达全局架构、工程契约和八个功能目录。
- Markdown 相对链接、反引号中的仓库路径与 Mermaid fence 有效。
- 功能目录都有 `index.md`，且没有孤儿功能 Spec。
- 新功能 Spec 不含 `TODO`、`TBD`、placeholder 等占位内容。
- Git/CI 模式下要求 Spec 已 tracked，并根据变更映射提示需要同步的功能域。

检查器不推断“图画得对不对”，也不以 Website 的 Docusaurus build 替代链接门禁；Website 当前 broken-link policy 是 warning。

## 无影响声明

纯测试、生成物、lockfile 或不改变契约的内部重排可以声明：

```text
spec-impact: none
reason: <说明为什么用户行为、接口、配置、状态和调用链均未改变>
```

架构、API/RPC、配置、存储、生命周期和 transport manifest 的变化不能只用空泛理由豁免，必须更新 Spec 或由 reviewer 明确批准。

## PR 前顺序

```mermaid
sequenceDiagram
    autonumber
    actor Dev as 二开开发者
    participant Issue as Issue 判断
    participant Code as 功能分支代码
    participant Spec as 功能 Spec
    participant Gate as 检查与本地实验
    participant PR as 功能 PR

    Dev->>Issue: 在 upstream 当前代码复现并核对设计意图
    alt 是可报告的问题
        Issue-->>Dev: 记录复现、期望与真实行为
    else 是二开需求或 intentional design
        Issue-->>Dev: 不冒充 upstream bug
    end
    Dev->>Code: 按单一功能实现
    Dev->>Spec: 同步设计、实现、图与验证
    Dev->>Gate: 单测/集成/运行态/Spec gate
    Gate-->>Dev: 给出通过证据与未验证项
    Dev->>PR: 提交一个可独立审阅的功能 PR
```

## 更新位置速查

| 变更 | 必须更新 |
|---|---|
| Agent loop、provider、tool schema | `features/agent-core/`，必要时更新全局架构 |
| Kanban API/DB/worker lifecycle | `features/kanban/` |
| 平台 adapter/session/delivery | `features/gateway/` |
| JSON-RPC/WS/PTY/stdio | 相关功能 + `engineering/shared-transports.md` |
| Electron/Tauri/React 状态 | Desktop 或 Installer 的 frontend/backend/flows |
| Website generator/deploy | `features/website/` |
| 功能或 package 边界 | 根入口、功能地图、项目架构和技术栈 |

