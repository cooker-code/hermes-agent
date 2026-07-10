# TUI 前端

`ui-tui/src/entry.tsx` 创建 `GatewayClient` 和 `App`。`useMainApp` 组合窄职责 hooks；输入提交由 `useSubmission.ts`/`submissionCore.ts` 驱动，事件集中由 `createGatewayEventHandler.ts` 归一化，session 生命周期由 `useSessionLifecycle.ts` 管理。

```mermaid
flowchart TB
    Entry["entry.tsx"] --> App["App"]
    App --> Main["useMainApp"]
    Main --> Submit["useSubmission"]
    Main --> Session["useSessionLifecycle"]
    Main --> Events["createGatewayEventHandler"]
    Main --> Prompts["approval / clarify / sudo / secret"]
    Submit --> Client["GatewayClient"]
    Session --> Client
    Events --> Transcript["transcript / activity / status"]
```

## 本地与远端命令

`/help`、`/quit`、`/clear`、`/resume`、`/copy`、`/paste` 等 client 命令先本地处理；其余通过 `slash.exec` 进入 Python `_SlashWorker`，必要时 fallback `command.dispatch`。Slash command canonical 定义仍来自 `hermes_cli/commands.py`。

## UI 状态

Ink/nanostores 保存 transcript 视图、composer、当前 prompt、activity 和连接状态。session 与 messages 的 canonical 数据在 Python SessionDB；重启后 UI 必须通过 `session.list/resume` 恢复，而不是相信旧内存。

## 恢复策略

- Python 子进程异常退出时按 bounded recovery 重启并恢复 session。
- Python 解析有明确路径链；找不到可运行解释器时显示错误，不静默卡住。
- Sidecar publisher 是 best effort；失败不能中断主 stdio terminal。
- 本地 slash command 成功后不再向服务端重复执行。

