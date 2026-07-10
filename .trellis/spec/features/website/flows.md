# Website 关键时序

## 用户视角：阅读 Skills Hub

```mermaid
sequenceDiagram
    autonumber
    actor User as 读者
    participant Page as Skills 页面
    participant Static as /docs/api 静态数据

    User->>Page: 打开 /docs/skills
    Page->>Static: fetch skills.json
    Page->>Static: fetch skills-meta.json
    alt skills 成功
        Static-->>Page: catalog
        opt meta 失败
            Page->>Page: 使用空 meta 降级
        end
        Page-->>User: 显示搜索、筛选和分页结果
    else skills 失败
        Page-->>User: 显示 loadError
    end
```

## 方法视角：本地构建

```mermaid
sequenceDiagram
    autonumber
    participant Npm as npm build
    participant Pre as prebuild.mjs
    participant Remote as 远程 skills index
    participant Py as Python generators
    participant Docusaurus as docusaurus build

    Npm->>Pre: run prebuild
    alt 本地 index 新鲜
        Pre->>Pre: 复用 24h cache
    else 需要刷新
        Pre->>Remote: download + JSON/skills array check
        alt 下载失败
            Pre->>Pre: 保留现有本地文件
        end
    end
    Pre->>Py: extract skills / llms / blueprints
    alt generator 失败
        Py-->>Pre: 写空 fallback 或 non-fatal warning
    else 成功
        Py-->>Pre: static/api + llms artifacts
    end
    Pre-->>Npm: continue
    Npm->>Docusaurus: build static site
```

## 方法视角：生产发布

```mermaid
sequenceDiagram
    autonumber
    participant CI as deploy-site.yml
    participant Index as skills index
    participant Gen as generators
    participant Build as Docusaurus build
    participant Pages as GitHub Pages
    participant Hook as Vercel hook

    CI->>Index: 复用 artifact/live 或 crawl
    CI->>CI: 校验健康且 skills >= 1500
    CI->>Gen: generate skill docs/catalog/llms
    Gen->>Gen: 改写 Skills sidebar block
    CI->>Build: build
    Build-->>CI: static artifact
    CI->>CI: copy to _site/docs + root llms files
    CI->>Pages: deploy
    opt release 或手工发布
        CI->>Hook: trigger Vercel
    end
```

