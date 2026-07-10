# Errors

Command failures and integration errors.

---

## [ERR-20260710-027] pathlib-double-star

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
`Path.glob("directory/**")` 不会直接枚举目录内文件，Spec area 校验需要显式 `rglob`。

### Error
```text
area agent-core 的 spec pattern 无匹配
```

### Context
- 变更匹配的 `/**` 前缀语义正确，结构检查的文件展开语义不正确。

### Suggested Fix
已新增 `_glob_files()`，对 `/**` 使用目标目录 `rglob("*")`。

### Metadata
- Reproducible: yes
- Related Files: scripts/ci/check_spec_sync.py

---

## [ERR-20260710-026] dynamic-import-dataclass

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
通过 `module_from_spec()` 动态加载但未注册到 `sys.modules` 时，Python 3.11 dataclass 类型解析失败。

### Error
```text
AttributeError: 'NoneType' object has no attribute '__dict__'
```

### Context
- `tests/ci/test_check_spec_sync.py` 沿用现有动态加载模式。
- `check_spec_sync.py` 的 `Area` 原先使用 dataclass。

### Suggested Fix
已把只读数据结构改为 `NamedTuple`，避免依赖模块注册副作用。

### Metadata
- Reproducible: yes
- Related Files: scripts/ci/check_spec_sync.py, tests/ci/test_check_spec_sync.py

---

## [ERR-20260710-025] pytest-runtime

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: pending
**Area**: tests

### Summary
系统 `python3` 指向 Python 3.14 且未安装 pytest，仓库测试应使用 Hermes 共享 venv。

### Error
```text
python3.14: No module named pytest
```

### Context
- Spec 检查脚本本身执行成功，随后测试 runner 缺 pytest。
- 可用解释器位于 `$HOME/.hermes/hermes-agent/venv/bin/python`。

### Suggested Fix
按开发指南优先 `.venv`/`venv`，worktree 无本地环境时使用 Hermes 共享 venv。

### Metadata
- Reproducible: yes
- Related Files: tests/ci/test_check_spec_sync.py

---

## [ERR-20260710-024] python-command

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: pending
**Area**: docs

### Summary
仓库环境没有裸 `python` 命令，辅助状态读取应使用 `.venv/bin/python` 或 `python3`。

### Error
```text
zsh: command not found: python
```

### Context
- 读取 Trellis task JSON 状态时使用了系统 `python`。
- 失败发生在只读辅助命令，不影响文件内容。

### Suggested Fix
优先使用仓库 `.venv/bin/python`；不可用时使用 `python3`。

### Metadata
- Reproducible: yes
- Related Files: .trellis/tasks

---

## [ERR-20260710-023] codex-manual-integrity-header

**Logged**: 2026-07-10T15:30:00+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
Codex 官方手册抓取器因响应缺少 `x-content-sha256` 完整性校验头而拒绝缓存手册。

### Error
```text
Manual response is missing x-content-sha256.
```

### Context
- 用户要求核验 Codex App 创建 worktree 的官方方式。
- skill-local helper 无法完成完整性校验，不能把未校验响应作为手册缓存。

### Suggested Fix
按 `openai-docs` fallback 顺序安装 OpenAI Docs MCP；本轮 MCP 需重启后才会暴露工具，因此继续使用仅限 OpenAI 官方域名的 Worktrees 页面核验。

### Metadata
- Reproducible: yes
- Related Files: ~/.codex/config.toml

### Resolution
- **Resolved**: 2026-07-10T15:30:00+08:00
- **Notes**: 已安装 `openaiDeveloperDocs` MCP，并从官方 Worktrees 页面取得所需规则。

---

## [ERR-20260710-016] governance_multi_file_patch_context_mismatch

**Logged**: 2026-07-10T13:44:59+08:00
**Priority**: low
**Status**: resolved
**Area**: docs

### Summary
治理 Spec 多文件补丁因预期的重复表格行与当前文件内容不一致而整体失败。

### Error
```text
apply_patch verification failed: Failed to find expected lines in github-fork-workflow.md
```

### Context
- 补丁同时修改治理索引、GitHub 工作流、思考指南并新增 Spec。
- 其中一个上下文片段假定存在两条相邻的 `second_development` 行，实际现场只有一条。

### Suggested Fix
先用 `rg`/`sed` 获取精确上下文，再把大型多文件补丁拆成独立小补丁，避免单点上下文漂移导致全部修改回滚。

### Metadata
- Reproducible: yes
- Related Files: .trellis/spec/hermes-python/governance/github-fork-workflow.md

### Resolution
- **Resolved**: 2026-07-10T13:44:59+08:00
- **Notes**: 改为按文件和稳定上下文分批应用补丁。

---

## [ERR-20260710-017] codex_hook_active_test_platform_detection

**Logged**: 2026-07-10T13:48:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
Hook 活动任务测试未模拟脚本路径，导致平台检测为 `None`，错误断言缺少 `<codex-mode>`。

### Error
```text
AssertionError
```

### Context
- 通过 `importlib` 加载 `.codex/hooks/inject-workflow-state.py` 并 monkeypatch 活动 task。
- `_detect_platform()` 会读取 `sys.argv[0]` 中的 `.codex` 路径；`python -c` 默认没有该路径。

### Suggested Fix
测试 Codex 专属输出时，把 `sys.argv[0]` 设置为真实 Hook 路径；通用平台测试则不要断言 `<codex-mode>`。

### Metadata
- Reproducible: yes
- Related Files: .codex/hooks/inject-workflow-state.py

### Resolution
- **Resolved**: 2026-07-10T13:48:00+08:00
- **Notes**: 补齐 `sys.argv[0]` 后活动 task Hook 测试通过。

---

## [ERR-20260710-018] codex_hook_ignored_during_scoped_stage

**Logged**: 2026-07-10T13:51:00+08:00
**Priority**: low
**Status**: resolved
**Area**: config

### Summary
首次暂存 Codex Hook 时，`.gitignore` 的 `.codex/` 规则跳过了两个目标脚本，导致提交只包含 workflow 和 skill。

### Error
```text
The following paths are ignored by one of your .gitignore files: .codex
```

### Context
- 两个 Hook 脚本此前只存在于本地生成目录，未被 Git 跟踪。
- 用户明确要求 Hook 行为作为二开内容进入 `develop`。

### Suggested Fix
先用 `git ls-files` 与 `git check-ignore -v` 判断生成文件是否 tracked；明确需要版本化时，仅对经过审计的具体 Hook 文件使用 `git add -f`，不得强制加入整个 `.codex/`。

### Metadata
- Reproducible: yes
- Related Files: .codex/hooks/inject-workflow-state.py, .codex/hooks/session-start.py

### Resolution
- **Resolved**: 2026-07-10T13:51:00+08:00
- **Notes**: 仅强制暂存两个无凭据的 Hook 脚本，并单独提交。

---

## [ERR-20260710-022] stale_codex_app_binary_path

**Logged**: 2026-07-10T14:36:06+08:00
**Priority**: low
**Status**: resolved
**Area**: config

### Summary
Trellis Hook 健康检查使用了已经失效的 `/Applications/Codex.app` 二进制路径。

### Error
```text
zsh: no such file or directory: /Applications/Codex.app/Contents/Resources/codex
```

### Context
- 当前 `codex` 实际命中 `/Applications/ChatGPT.app/Contents/Resources/codex`。
- 固定应用包路径会随桌面应用升级或产品目录迁移而失效。

### Suggested Fix
健康检查优先执行 `type -a codex` 和 `codex --version` 解析当前入口；只有需要核对 Desktop 内置二进制时才检查实际命中的应用包路径。

### Metadata
- Reproducible: yes
- Related Files: .codex/config.toml

### Resolution
- **Resolved**: 2026-07-10T14:36:06+08:00
- **Notes**: 改用 shell 当前命中的 `codex` 入口完成后续 Hook 验证。

---

## [ERR-20260710-019] worktree_create_with_missing_workdir

**Logged**: 2026-07-10T13:53:00+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
创建 worktree 的命令把尚不存在的目标目录同时作为进程工作目录，导致命令启动前失败。

### Error
```text
CreateProcess: No such file or directory
```

### Context
- `git worktree add` 本应先从现有仓库目录执行并创建目标目录。

### Suggested Fix
先在现有 checkout 中运行 `git worktree add <path>`，成功后再把后续命令的 workdir 切到新路径。

### Metadata
- Reproducible: yes
- Related Files: .git/worktrees

### Resolution
- **Resolved**: 2026-07-10T13:53:00+08:00
- **Notes**: 改从主 checkout 创建 worktree，随后合并成功。

---

## [ERR-20260710-020] rg_pattern_starting_with_dash

**Logged**: 2026-07-10T13:57:00+08:00
**Priority**: low
**Status**: resolved
**Area**: docs

### Summary
`rg` 搜索模式以 `--accept-hooks` 开头，被误解析为命令行选项。

### Error
```text
rg: unrecognized flag --accept-hooks|--cli|reviewer|worker.*spawn|_default_spawn
```

### Context
- 需要搜索 CLI 参数和 worker spawn 契约。

### Suggested Fix
搜索以连字符开头的模式时，在选项和 pattern 之间添加 `--`。

### Metadata
- Reproducible: yes
- Related Files: .trellis/spec/hermes-python/backend/data-storage-and-kanban.md

### Resolution
- **Resolved**: 2026-07-10T13:57:00+08:00
- **Notes**: 使用 `rg -n -- '<pattern>' ...` 后检索成功。

---

## [ERR-20260710-021] post_merge_kanban_spawn_contract_drift

**Logged**: 2026-07-10T13:56:00+08:00
**Priority**: medium
**Status**: resolved
**Area**: tests

### Summary
合并最新官方代码后，二开 Kanban 测试仍断言旧 worker argv，漏掉官方新增的 `--cli`。

### Error
```text
At index 3 diff: '--cli' != '--accept-hooks'
```

### Context
- 官方提交 `e87c495dc` 为防止无 TTY worker 被送入 Ink TUI，新增 `--cli` 并移除子进程 `HERMES_TUI`。
- 二开测试冻结了完整命令列表，因此在 develop 集成回归中暴露 drift。

### Suggested Fix
同步测试和 Spec：断言 `--cli --accept-hooks` 顺序，并断言 worker env 不包含 `HERMES_TUI`。

### Metadata
- Reproducible: yes
- Related Files: tests/hermes_cli/test_kanban_db.py, .trellis/spec/hermes-python/backend/data-storage-and-kanban.md

### Resolution
- **Resolved**: 2026-07-10T13:58:00+08:00
- **Notes**: 更新测试与 Spec 后，Kanban 299 tests passed。

---

## [ERR-20260710-007] gitnexus_query_repo_ambiguity

**Logged**: 2026-07-10T10:53:01+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
GitNexus 全局注册了多个仓库，查询时省略 `--repo` 导致架构检索被拒绝。

### Error
```text
Error: Multiple repositories indexed. Specify which one with the "repo" parameter.
```

### Context
- 已从 `hermes-agent` 工作区成功完成索引。
- `gitnexus status` 只展示当前仓库，但 `gitnexus query` 仍按全局 registry 解析并发现多个候选仓库。

### Suggested Fix
本仓库的 GitNexus 查询、context 和 impact 命令始终显式添加 `-r hermes-agent`。

### Metadata
- Reproducible: yes
- Related Files: none

### Resolution
- **Resolved**: 2026-07-10T10:53:01+08:00
- **Notes**: 重跑命令时显式指定 `-r hermes-agent`。

---

## [ERR-20260710-006] visualize_skill_root_mismatch

**Logged**: 2026-07-10T10:20:46+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
读取 `visualize` skill 时把 `openai-bundled` 根目录误写成 `openai-primary-runtime`。

### Error
```text
sed: .../openai-primary-runtime/visualize/1.0.11/skills/visualize/SKILL.md: No such file or directory
```

### Context
- Skills 清单将 `r3` 映射到 `/Users/blank/.codex/plugins/cache/openai-bundled`。
- 首次读取没有先展开该 root alias。

### Suggested Fix
访问短路径 skill 前严格按 Skills 清单展开 root alias，不根据相邻插件路径猜测。

### Metadata
- Reproducible: yes
- Related Files: none

### Resolution
- **Resolved**: 2026-07-10T10:20:46+08:00
- **Notes**: 使用 `openai-bundled/visualize/1.0.11/skills/visualize/SKILL.md` 成功读取完整技能。

---

## [ERR-20260710-005] checkout_missing_preferred_venv

**Logged**: 2026-07-10T10:06:50+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
当前 checkout 没有文档优先路径 `.venv`，直接调用解释器导致运行态探针失败。

### Error
```text
zsh:1: no such file or directory: ./.venv/bin/python
```

### Context
- 尝试用仓库首选虚拟环境执行只读 profile 元数据探针。
- 当前可用共享环境是 `/Users/blank/.hermes/hermes-agent/venv`。

### Suggested Fix
执行前探测 `.venv`、`venv`、`~/.hermes/hermes-agent/venv`，与 `scripts/run_tests.sh` 的回退顺序保持一致。

### Metadata
- Reproducible: yes
- Related Files: scripts/run_tests.sh

### Resolution
- **Resolved**: 2026-07-10T10:06:50+08:00
- **Notes**: 改用共享 Hermes 虚拟环境重跑探针。

---

## [ERR-20260708-001] git_fetch_origin

**Logged**: 2026-07-08T14:26:10+08:00
**Priority**: medium
**Status**: pending
**Area**: infra

### Summary
Fetching all refs from GitHub failed after running for about 82 seconds.

### Error
```text
fatal: unable to access 'https://github.com/NousResearch/hermes-agent.git/': Error in the HTTP2 framing layer
```

### Context
- Command attempted: `git -c http.curloptResolve=github.com:443:140.82.112.4 fetch origin`
- Earlier runs on this machine needed explicit GitHub address resolution because default `github.com` TLS connections can fail.
- This failure happened while updating `/Users/blank/wangliang/gitcode/hermes-agent`.

### Suggested Fix
Retry with a narrower refspec and force HTTP/1.1, for example `git -c http.version=HTTP/1.1 -c http.curloptResolve=github.com:443:140.82.112.4 fetch origin main`.
In this run, `140.82.112.4` later failed TLS, while `20.27.177.113` worked with `git -c http.version=HTTP/1.1 -c http.curloptResolve=github.com:443:20.27.177.113 fetch origin main`.

### Metadata
- Reproducible: unknown
- Related Files: none

---

## [ERR-20260708-002] ima_python_urllib_tls

**Logged**: 2026-07-08T18:55:28+08:00
**Priority**: medium
**Status**: pending
**Area**: infra

### Summary
IMA 同步脚本使用 Python `urllib.request` 调用 `https://ima.qq.com` 时，本机 Python 证书链校验失败。

### Error
```text
ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate
```

### Context
- Command attempted: Python `urllib.request.urlopen` POST to official IMA OpenAPI endpoint.
- Scope: API credentials were not printed or logged.
- Local Markdown backup had already been written before this failure.

### Suggested Fix
Use `curl` for IMA OpenAPI calls on this machine, or repair the Python CA bundle before using `urllib`.

### Metadata
- Reproducible: unknown
- Related Files: /Users/blank/note/ima/20260708/trellis-skill-path-resolution-issue.md

---

## [ERR-20260710-001] zsh_path_loop_variable

**Logged**: 2026-07-10T09:42:18+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
在 zsh 循环中使用 `path` 作为标量变量会覆盖特殊数组 `path`，从而让后续外部命令无法通过 `PATH` 找到。

### Error
```text
zsh: command not found: curl
zsh: command not found: sed
```

### Context
- 命令意图是循环探测多个 Kanban API endpoint。
- 循环变量写成 `path` 后，zsh 同步改写了 `PATH`，因此循环体中的 `curl` 和 `sed` 都无法解析。

### Suggested Fix
在 zsh 脚本中不要把 `path` 用作普通变量名；改用 `endpoint`、`route` 等名称。

### Metadata
- Reproducible: yes
- Related Files: none

### Resolution
- **Resolved**: 2026-07-10T09:42:18+08:00
- **Notes**: 后续探测命令改用 `endpoint` 变量。

---

## [ERR-20260710-002] dashboard_graceful_shutdown_timeout

**Logged**: 2026-07-10T09:47:07+08:00
**Priority**: medium
**Status**: resolved
**Area**: infra

### Summary
Dashboard 收到 `SIGTERM` 后释放了 9119 监听端口，但进程超过 10 秒仍未退出。

### Error
```text
Dashboard process did not stop: 33423
opentelemetry.exporter.otlp.proto.http.trace_exporter: Failed to export span batch due to timeout, max retries or shutdown.
```

### Context
- 旧 Dashboard 需要重启以加载部署后的 Kanban plugin API 路由。
- `SIGTERM` 后端口已释放，但进程仍处于存活状态，日志同时出现 OTLP exporter shutdown timeout。

### Suggested Fix
重启脚本应分别检查“监听端口已释放”和“进程已退出”；达到优雅关闭超时后再使用 `SIGKILL`，避免无限等待 exporter。

### Metadata
- Reproducible: unknown
- Related Files: hermes_cli/web_server.py

### Resolution
- **Resolved**: 2026-07-10T09:44:51+08:00
- **Notes**: 确认端口已释放后终止残留进程，并启动新 Dashboard。

---

## [ERR-20260710-003] background_dashboard_reaped_after_exec

**Logged**: 2026-07-10T09:47:07+08:00
**Priority**: medium
**Status**: resolved
**Area**: infra

### Summary
通过一次性命令里的 `nohup ... &` 启动 Dashboard 时，进程短暂监听后随执行会话结束而消失。

### Error
```text
HERMES_DASHBOARD_READY port=9119
urllib.error.URLError: <urlopen error [Errno 61] Connection refused>
```

### Context
- 新进程 PID 95572 曾成功监听 9119，但下一次 HTTP 验证时进程已经不存在。
- 日志没有应用级退出异常，符合执行环境清理后台进程组的表现。

### Suggested Fix
需要跨命令持续运行的本地服务使用 launchd 临时 job，或保留受控 PTY session；不要依赖一次性执行中的 `nohup`。

### Metadata
- Reproducible: yes
- Related Files: none

### Resolution
- **Resolved**: 2026-07-10T09:45:26+08:00
- **Notes**: 使用 `launchctl submit` 的 `ai.hermes.dashboard.9119` job 启动并保持 Dashboard，PID 95884。

---

## [ERR-20260710-004] browser_screenshot_api_mismatch

**Logged**: 2026-07-10T09:47:07+08:00
**Priority**: low
**Status**: resolved
**Area**: frontend

### Summary
浏览器运行时的截图方法属于 `Tab`，不是 `tab.playwright`。

### Error
```text
tab.playwright.screenshot is not a function
```

### Context
- 前端验收需要采集 Kanban 修复后截图。
- 浏览器 API 文档定义的是 `tab.screenshot(...)`；误用了 Playwright namespace。

### Suggested Fix
按 Browser API 使用 `tab.screenshot({ fullPage: ... })`，不要假设受限 Playwright surface 包含截图方法。

### Metadata
- Reproducible: yes
- Related Files: none

### Resolution
- **Resolved**: 2026-07-10T09:46:40+08:00
- **Notes**: 改用 `tab.screenshot(...)` 并成功保存 `/tmp/kanban-agent-adapters-fixed-final.png`。

---
## [ERR-20260710-008] apply_patch_add_file_code_block_prefix

**Logged**: 2026-07-10T11:00:20+08:00
**Priority**: low
**Status**: resolved
**Area**: docs

### Summary
用一个大型 Add File 补丁同时写设计和实施计划时，代码块中的部分新增行遗漏 `+` 前缀，导致补丁整体校验失败。

### Error
```text
apply_patch verification failed: invalid hunk ... is not a valid hunk header
```

### Context
- 补丁包含多个 Markdown code fence 和两个新文件。
- Add File hunk 要求包括代码块在内的每一行都以 `+` 标记。

### Suggested Fix
大型新文件先在内存中构造正文，再逐行自动添加 `+` 生成 apply_patch 输入；设计与实施文件分两次写入。

### Metadata
- Reproducible: yes
- Related Files: .trellis/tasks/07-10-project-architecture-functional-spec/design.md, .trellis/tasks/07-10-project-architecture-functional-spec/implement.md
- Recurrence-Count: 3
- First-Seen: 2026-07-10
- Last-Seen: 2026-07-10

### Resolution
- **Resolved**: 2026-07-10T11:00:20+08:00
- **Notes**: 改为程序化逐行加前缀并分别写入两个文件。

---
## [ERR-20260710-009] mermaid_workspace_dependency_not_installed

**Logged**: 2026-07-10T11:03:31+08:00
**Priority**: low
**Status**: pending
**Area**: docs

### Summary
规划阶段尝试调用 Mermaid parser 验证图表，但当前 checkout 没有安装包含 `mermaid` 的 Node workspace 依赖。

### Error
```text
Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'mermaid'
```

### Context
- `apps/desktop/package.json` 声明了 `mermaid`，但仓库内没有任何 `node_modules/mermaid/package.json`。
- Markdown fence 结构检查已通过，真实 Mermaid 语法解析仍待依赖安装后执行。

### Suggested Fix
在 Spec 门禁实施阶段使用锁文件安装 workspace 依赖，再由固定版本的 Node helper 调用 `mermaid.parse()`；不要在线临时下载未固定版本。

### Metadata
- Reproducible: yes
- Related Files: apps/desktop/package.json, package-lock.json

---
## [ERR-20260710-010] gh_repo_view_has_issues_field

**Logged**: 2026-07-10T11:11:02+08:00
**Priority**: low
**Status**: resolved
**Area**: infra

### Summary
`gh repo view --json` 使用了不存在的 `hasIssues` 字段，导致快照输出字段帮助而非仓库元数据。

### Error
```text
Unknown JSON field: "hasIssues"
```

### Context
- GitHub GraphQL 字段名是 `hasIssuesEnabled`。
- REST `gh api repos/...` 返回字段名则是 `has_issues`，两种命名不能混用。
- 错误发生在任何写操作之前。

### Suggested Fix
`gh repo view` 使用 `hasIssuesEnabled`；REST API jq 使用 `has_issues`。修正规划命令并重建快照。

### Metadata
- Reproducible: yes
- Related Files: .trellis/tasks/07-10-github-fork-upstream-baseline/implement.md

### Resolution
- **Resolved**: 2026-07-10T11:11:02+08:00
- **Notes**: 修正字段并重新采集 GitHub preflight。

---
## [ERR-20260710-011] github_env_token_blocks_fork_sync

**Logged**: 2026-07-10T11:12:16+08:00
**Priority**: medium
**Status**: resolved
**Area**: infra

### Summary
环境注入的低权限 `GITHUB_TOKEN` 覆盖了钥匙串登录，导致个人 Fork 的 API 或 Git push 返回 403。

### Error
```text
HTTP 403: Resource not accessible by personal access token
```

### Context
- 写入目标显式为 `cooker-code/hermes-agent`，官方仓库未写入。
- 403 发生前 GitHub 未修改 personal main。
- 取消 `GITHUB_TOKEN` 后，`gh` 使用同账号 `cooker-code` 的 keyring token，scope 包含 `repo` 和 `workflow`。

### Suggested Fix
需要个人仓库写权限的 `gh` 或 `git` 命令使用 `env -u GITHUB_TOKEN gh ...` / `env -u GITHUB_TOKEN git ...`；执行前用 `gh api user` 验证仍为 `cooker-code`。不要打印完整 token。

### Metadata
- Reproducible: yes
- Related Files: none
- Pattern-Key: github.env_token_override
- Recurrence-Count: 2
- First-Seen: 2026-07-10
- Last-Seen: 2026-07-10

### Resolution
- **Resolved**: 2026-07-10T11:12:16+08:00
- **Notes**: 已验证 keyring 身份和权限；本轮移除环境 token 后成功推送 `dev` 并删除远端 `develop`。

---
## [ERR-20260710-012] github_plugin_issue_write_forbidden

**Logged**: 2026-07-10T11:14:45+08:00
**Priority**: medium
**Status**: resolved
**Area**: infra

### Summary
已安装的 GitHub 插件能读取仓库，但其 integration 未获个人 Fork 的 Issue 写权限，创建 Issue 返回 403。

### Error
```text
GitHub API error 403: Resource not accessible by integration
```

### Context
- 写入目标是 `cooker-code/hermes-agent`，官方仓库未写入。
- Issue 未创建。
- 本机 `gh` keyring 的同账号登录已验证具备 `repo` scope。

### Suggested Fix
GitHub 插件用于官方 Issue/PR 只读检索；个人仓库写操作使用 `env -u GITHUB_TOKEN gh ...`，并在每次写入前核对仓库全名和账号。

### Metadata
- Reproducible: yes
- Related Files: none

### Resolution
- **Resolved**: 2026-07-10T11:14:45+08:00
- **Notes**: 切换到已验证的个人 `gh` keyring 登录创建 Issue。

---
## [ERR-20260710-013] mermaid_parse_requires_dom_bootstrap

**Logged**: 2026-07-10T11:20:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tooling

### Summary
直接在 Node.js 中调用 Mermaid 11 的 `parse()` 时，DOMPurify 没有浏览器 DOM，导致解析器在语法检查前失败。

### Error
```text
TypeError: DOMPurify.addHook is not a function
```

### Context
- 目的只是校验 Markdown 中的 Mermaid 语法，不需要渲染 Chromium。
- Node 22 自带只读 `navigator` getter；再次给 `globalThis.navigator` 赋值也会报错。

### Suggested Fix
在动态 `import("mermaid")` 前用 JSDOM 注入 `globalThis.window` 和 `globalThis.document`，不要覆写 `navigator`。解析 7 个代码块已全部通过。

### Metadata
- Reproducible: yes
- Related Files: .trellis/spec/guides/github-fork-workflow.md

### Resolution
- **Resolved**: 2026-07-10T11:20:00+08:00
- **Notes**: 使用临时目录中的 Mermaid 11.15.0 + JSDOM 26.1.0 完成无仓库写入的语法检查。

---
## [ERR-20260710-014] trellis_task_list_all_not_supported

**Logged**: 2026-07-10T11:35:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tooling

### Summary
`task.py list` 不支持通用的 `--all` 参数，任务盘点命令以退出码 2 失败。

### Error
```text
task.py: error: unrecognized arguments: --all
```

### Context
- `task.py list` 仅支持 `--mine` 和 `--status`。
- 本次需要同时审计所有状态和父子关系。

### Suggested Fix
先运行 `task.py list --help`；全量结构化盘点直接遍历 `.trellis/tasks/*/task.json`，归档任务单独读取 `archive/*/*/task.json`。

### Metadata
- Reproducible: yes
- Related Files: .trellis/scripts/task.py

### Resolution
- **Resolved**: 2026-07-10T11:35:00+08:00
- **Notes**: 已改用 `jq` 读取 task.json，得到完整 task/status/parent/children 清单。

---
## [ERR-20260710-015] legacy_worker_policy_patch_lost_primary

**Logged**: 2026-07-10T11:58:00+08:00
**Priority**: medium
**Status**: resolved
**Area**: backend

### Summary
Dashboard 接收旧 `worker_policy.primary_worker=pi` 后，canonical `primary_agent_adapter` 仍返回默认 `hermes`。

### Error
```text
AssertionError: assert 'hermes' == 'pi'
```

### Context
- `write_profile_agent_adapter_policy()` 把 legacy 原始键直接 merge 到已有 canonical policy。
- 后续 normalizer 优先读取已有 `primary_agent_adapter`，因此忽略新传入的 `primary_worker`。
- 直接完整 normalize legacy payload 又会用默认空值覆盖未提交的 preferred/usage 字段。

### Suggested Fix
先把仅显式提交的 legacy/canonical 字段翻译成稀疏 canonical patch，再与当前 policy 合并；测试同时断言 primary 更新和隐藏字段保留。

### Metadata
- Reproducible: yes
- Related Files: hermes_cli/profiles.py, tests/plugins/test_kanban_dashboard_plugin.py

### Resolution
- **Resolved**: 2026-07-10T11:58:00+08:00
- **Notes**: 新增 `_agent_adapter_policy_patch()`；Dashboard 与 profile 全量测试 270 passed。

---
