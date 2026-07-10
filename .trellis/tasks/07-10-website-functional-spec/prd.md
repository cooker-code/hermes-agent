# 建立 Website 文档站功能 Spec

## Goal

把 `website/` 作为独立 Docusaurus 产品面说明，覆盖内容组织、MDX/Mermaid、生成数据、i18n、构建与发布，不与运行态 Web Dashboard 混写。

## Requirements

- 在 `.trellis/config.yaml` 和 Spec 导航中建立独立 `website` package/layer。
- 覆盖 Docusaurus 配置、docs/blog/pages、MDX 组件、Mermaid、i18n 和静态资源边界。
- 覆盖 skills/automation 等 prebuild 数据生成、类型检查、diagram lint、build 和部署流程。
- 配置内容/生成物依赖图、prebuild/build/deploy 时序和失败恢复路径。
- 标明生成文件、源码文档和最终发布产物的 owner 与 Git 跟踪策略。

## Acceptance Criteria

- [ ] Website 能被 package context 和全局导航独立发现。
- [ ] Website 技术栈、内容 owner、生成物和发布边界不与 Web Dashboard 混写。
- [ ] build/deploy 流程图使用真实脚本、配置和 CI 入口，并引用代表测试。
- [ ] Website typecheck、diagram lint 和可行的 build 验证通过。
