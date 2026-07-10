# Website

Website 是 Docusaurus 静态文档产品，发布在 `/docs/`。它没有 Hermes runtime backend；Python/Node 脚本只在构建时把 skills、automation blueprints 和 llms 文本生成成静态输入。

```mermaid
flowchart LR
    Docs["website/docs + i18n + src"] --> Build["Docusaurus build"]
    Skills["skills/**/SKILL.md"] --> GenSkills["skill generators"] --> Static["static/api + generated MDX"]
    Cron["cron.blueprint_catalog"] --> GenBP["blueprint generator"] --> Static
    Docs --> Build
    Static --> Build
    Build --> Artifact["static site artifact"]
    Artifact --> Pages["GitHub Pages"]
    Artifact --> Vercel["Vercel hook"]
```

## 阅读顺序

1. [内容、生成物与构建](./implementation.md)
2. [构建和发布时序](./flows.md)

## 边界

- 人工源：`website/docs/**`、`website/i18n/zh-Hans/**`、`website/src/**`、`website/static/**`、`website/sidebars.ts`。
- Skill 生成页的 canonical source 是 `skills/**/SKILL.md`；不要手改生成 MDX。
- Website 不是 `web/` Dashboard，也不读 SessionDB/Agent runtime。
- 本地 prebuild 允许数据源降级；生产 deploy 对 skills index 健康度更严格。

## 技术栈与验证

- Node >=20、Docusaurus 3.9、React 19、MDX 3、Mermaid、local search。
- Python 3.11 构建脚本、GitHub Pages、可选 Vercel hook。
- `python -m pytest tests/website -q`
- `npm run --prefix website typecheck`
- `npm run --prefix website lint:diagrams`
- `npm run --prefix website build`

当前 Docusaurus broken links/markdown links 是 warning；build 通过不等于所有链接正确。

