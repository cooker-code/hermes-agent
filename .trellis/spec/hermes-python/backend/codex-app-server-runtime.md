# Codex App-Server Runtime

## Scenario: 配置 Codex CLI 二进制

### 1. Scope / Trigger

- Trigger：修改 `model.openai_runtime=codex_app_server`、Codex CLI 探测、`AIAgent` 初始化或 `CodexAppServerSession` 构造。
- 桌面 App 内置的 Codex CLI 可能不在非交互 shell `PATH`；状态检查和实际 session 必须使用同一个二进制。
- `model.codex_bin` 是行为配置，不是 secret，必须写入 profile/root `config.yaml`，不能新增 `.env` 变量。

### 2. Signatures

- `hermes_cli.codex_runtime_switch.get_configured_codex_bin(config: dict) -> Optional[str]`
- `hermes_cli.codex_runtime_switch.check_codex_binary_ok(codex_bin: Optional[str] = None) -> tuple[bool, Optional[str]]`
- `agent.agent_init.init_agent(...) -> AIAgent`，设置 `agent.codex_bin: Optional[str]`
- `agent.codex_runtime.run_codex_app_server_turn(...)`
- `CodexAppServerSession(cwd=..., codex_bin=<configured-or-default>, ...)`

### 3. Contracts

```yaml
model:
  openai_runtime: codex_app_server
  codex_bin: /Applications/Codex.app/Contents/Resources/codex
```

- 缺失、`null`、空字符串或纯空白：标准化为 `None`，binary check 和 session 使用 `codex`。
- 非空值：转成字符串并 `strip()`；binary check、状态消息和 session spawn 使用该精确值。
- 不修改 `PATH`，不把路径复制到环境变量，也不在日志中输出凭据。

### 4. Validation & Error Matrix

| 条件 | 行为 |
|---|---|
| 未配置 | 检查并启动 `codex` |
| 配置的绝对路径可执行 | 状态展示路径和版本；session 使用同一路径 |
| 路径不存在/不可执行 | binary check 失败并提示修正 `model.codex_bin` |
| 配置值为空白 | 视为未配置，不向 subprocess 传空命令 |
| app-server session 已存在 | 沿用现有 session/thread 生命周期，不因重复读取配置重建 |

### 5. Good / Base / Bad Cases

- Good：Mac Desktop 用户配置 App bundle 内 Codex 路径，status 与真实 session 使用同一文件。
- Base：全局安装 `codex` 且在 PATH，不配置新字段，行为完全不变。
- Bad：状态检查使用绝对路径，但 session 仍调用 PATH 中的 `codex`；这会出现“检查通过、启动错误版本/失败”。
- Bad：配置错误时静默回退 PATH；这会掩盖配置错误并破坏可复现性。

### 6. Tests Required

- Runtime switch：配置路径传给 binary check，状态消息包含路径；默认路径保持兼容。
- Agent integration：`load_config()` 的 `model.codex_bin` 最终进入 `CodexAppServerSession.__init__`。
- Transport 回归：现有 binary version、thread start/resume、event 和错误测试保持通过。
- 静态检查：三个修改模块通过 `py_compile`。

### 7. Wrong vs Correct

#### Wrong

```python
check_codex_binary(codex_bin=configured_path)
CodexAppServerSession(cwd=cwd)  # 实际又使用默认 "codex"
```

#### Correct

```python
agent.codex_bin = configured_path or None
check_codex_binary(codex_bin=agent.codex_bin or "codex")
CodexAppServerSession(cwd=cwd, codex_bin=agent.codex_bin or "codex")
```
