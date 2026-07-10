# 建立 Gateway 与平台接入功能 Spec

## Goal

按“外部平台消息如何进入 Hermes、如何复用会话并返回结果”的功能链路说明 Gateway、platform adapter、session、hooks、commands、attachments 和 delivery。

## Deliverables

- `.trellis/spec/features/gateway/index.md`
- `.trellis/spec/features/gateway/platform-adapters.md`
- `.trellis/spec/features/gateway/backend.md`
- `.trellis/spec/features/gateway/flows.md`

## Acceptance Criteria

- [ ] Telegram/Discord/Slack 等平台共享接口与差异化入口清晰。
- [ ] event → session → AIAgent → progress/result delivery 的真实方法链可阅读。
- [ ] slash command、hook、附件、线程/用户映射和错误恢复有源码证据。
- [ ] 不把平台 adapter 误称传统前端；技术栈和测试按接入层/后端分开。

## Out of Scope

- 不逐个平台复制同构代码；选择代表 adapter 并说明扩展协议。
