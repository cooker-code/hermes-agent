# GitHub Fork 基线迁移前快照

## 记录时间

- 2026-07-10（北京时间）
- 目的：为 remote、Fork main、develop、Issues 和个人 Issue 操作提供回滚证据。
- 安全约束：未记录 token、cookie、环境变量或文件内容。

## 本地 Git 快照

输出顺序：当前分支、HEAD、当前 official tracking ref、merge base、ahead/behind、remote、porcelain 路径数、porcelain SHA-256、已跟踪修改路径数、未跟踪路径数。

~~~text
feat/kanban-worker-roster
2089be42e79aafe633538ca67bbcfe0033971506
cbdf87b21fed78e0660da93e87c534929d9aa130
48788032da2e88f0a010791a61667539272df65b
110	5
origin	https://github.com/NousResearch/hermes-agent.git (fetch)
origin	https://github.com/NousResearch/hermes-agent.git (push)
263
d4fd196e688305d6baf0c1e3a4bff87b52435eaaaae0285c1d62c82e8528441b  -
28
235
~~~

## GitHub 快照

输出顺序：登录身份、个人 Fork 元数据、official main、personal main、Fork compare、develop 探针。

~~~json
{"login":"cooker-code"}
{"defaultBranchRef":{"name":"main"},"hasIssuesEnabled":false,"isFork":true,"nameWithOwner":"cooker-code/hermes-agent","parent":{"id":"R_kgDOPRF1Gw","name":"hermes-agent","owner":{"id":"O_kgDOB_9BPQ","login":"NousResearch"}},"url":"https://github.com/cooker-code/hermes-agent"}
{"official_main":"1a477697156cd50a3c2fc5d6a10af6ca89f02d06"}
{"personal_main":"cd7150a195f328c38050b4a0de5ed6491d7792ed"}
{"ahead_by":0,"behind_by":8545,"merge_base":"cd7150a195f328c38050b4a0de5ed6491d7792ed","status":"behind"}
{"message":"Branch not found","documentation_url":"https://docs.github.com/rest/branches/branches#get-a-branch","status":"404"}gh: Branch not found (HTTP 404)
~~~

## 解释

- 当前 `origin` 仍是官方仓库；remote 调整尚未执行。
- remote/GitHub 操作完成且尚未写 Spec 前，porcelain 路径数和 SHA-256 必须与本快照一致。
- personal main 当前是 official main 的纯 behind 分支，允许无 force fast-forward。
- `develop` 当前不存在；创建时必须使用同步后的 personal main SHA。
