# Implementation Plan

1. 读取 Trellis backend 规范，确认 Kanban/test 修改边界。
2. 增强 worker route 单元测试：
   - `hermes` legacy/profile 路由。
   - `codex` enabled adapter availability。
   - `pi` enabled adapter availability。
3. 增强 dispatcher spawn 单元测试：
   - 外部 adapter 对 `codex` 和 `pi` 生成正确 argv/env/cwd/log。
   - 参数化列表不包含 `claude-code`。
4. 部署并重启服务验证：
   - 备份并同步 `hermes_cli/kanban_db.py` / `hermes_cli/kanban_workers.py` 到 `/Users/blank/.hermes/hermes-agent`。
   - 重启 `ai.hermes.gateway`。
   - 临时配置 smoke worker，验证 gateway 实际 spawn `hermes`、`codex`、`pi` 并回写完成。
   - 恢复真实配置、删除 smoke board、再次重启 gateway。
5. 运行本地目标测试：
   - `scripts/run_tests.sh tests/hermes_cli/test_kanban_worker_routes.py -q`
   - `scripts/run_tests.sh tests/hermes_cli/test_kanban_db.py -q -k "adapter or reviewer_profile"`
6. 写入 `verification.md`，记录本地真实配置检查、服务部署验证和 pytest 结果。
