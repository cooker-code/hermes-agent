# Website 实现

## 内容与生成物所有权

| 内容 | Canonical source | 生成/消费 |
|---|---|---|
| 产品文档和中文翻译 | `website/docs/**`、`website/i18n/zh-Hans/**` | Docusaurus |
| 页面与样式 | `website/src/**` | React/Docusaurus |
| 导航大纲 | `website/sidebars.ts` | Docusaurus；Skills block 可由 generator 改写 |
| Skill 页面/catalog | `skills/**/SKILL.md`、optional skills | `generate-skill-docs.py` / `extract-skills.py` |
| Automation catalog | `cron.blueprint_catalog` | `extract-automation-blueprints.py` |
| LLM 文本 | docs/source content | `generate-llms-txt.py` |
| Skills 汇总 index | 线上或本地 `static/api/skills-index.json` | prebuild/deploy health gate |

## 本地 prebuild

`website/scripts/prebuild.mjs` 在 start/build 前依次执行：

1. 24 小时内复用 `skills-index.json`，否则下载；失败保留本地。
2. `extract-skills.py` 生成 `skills.json`/`skills-meta.json`；缺 Python/PyYAML 或失败时写空 `skills.json`。
3. `generate-llms-txt.py` 生成 `llms.txt`/`llms-full.txt`；失败 non-fatal。
4. `extract-automation-blueprints.py` 生成 JSON；异常写空数组。

```mermaid
stateDiagram-v2
    [*] --> loading
    loading --> ready: skills + meta 加载成功
    loading --> degraded: meta 失败，使用空 meta
    loading --> error: skills.json 请求失败
    ready --> filtered: 搜索/分页
    degraded --> filtered: 搜索/分页
    error --> loading: 用户刷新/重试
```

`src/pages/skills/index.tsx` 懒加载 `/docs/api/skills.json`，搜索预计算 haystack、150ms debounce、每页 60 条。Automation catalog 同样必须显示 loading/error/empty，而不是空白。

## 发布门禁

`docs-site-checks.yml` 使用 Node 22、Python 3.11，运行 generator、diagram lint 和 Docusaurus build。`deploy-site.yml` 对 skills index 强制健康度和至少 1500 skills，构建后部署 `_site/docs`，并把 llms 两个文件复制到站点根。

Website 不在通用 TS typecheck matrix，docs CI 也未单独运行 `npm run typecheck`；build 是当前 CI 的 TS/MDX 集成验证，但本地修改 TS 页面仍应显式 typecheck。

## 修改规则

- 改 SKILL frontmatter/布局：更新 generator 与 generator 测试，不手工修生成页。
- 改 sidebar Skills block：确认 generator 不会在下次构建覆盖意图。
- 改 Mermaid：运行 `lint:diagrams` 和 build。
- 改数据 fallback：同时说明本地容错与生产健康门禁的差异。
- 改 base URL、locale、edit URL：更新部署和链接验证。

