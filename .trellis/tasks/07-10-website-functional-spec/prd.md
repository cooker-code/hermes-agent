# 建立 Website 文档站功能 Spec

## Goal

把 Docusaurus Website 作为独立产品面，说明内容组织、MDX/Mermaid、i18n、生成数据、构建和发布，不与 Web Dashboard 混写。

## Deliverables

- `.trellis/spec/features/website/index.md`
- `.trellis/spec/features/website/implementation.md`
- `.trellis/spec/features/website/flows.md`

## Acceptance Criteria

- [x] 内容 owner、生成物、静态资源、i18n 和部署边界清晰。
- [x] prebuild/build/deploy 与失败恢复使用真实脚本/CI 时序。
- [x] Docusaurus 技术栈、MDX/Mermaid 和代表验证命令有证据。
- [x] Website 与运行态 Web Dashboard 导航完全分开。
