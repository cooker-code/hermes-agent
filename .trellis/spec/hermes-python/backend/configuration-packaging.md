# 配置与打包

## 配置分层

用户可见行为配置放 `~/.hermes/config.yaml`，秘密放 `~/.hermes/.env`。

- 非秘密行为设置不要新增 `HERMES_*` env var 作为用户入口。
- `.env` 只存 API key、token、password 等秘密。
- 配置读写走 `hermes_cli/config.py`，它负责默认值、坏 YAML 备份、warning 去重和安全写入。
- dashboard env writer 有 denylist，不能写 `PATH`、`PYTHONPATH`、`LD_PRELOAD`、`HERMES_HOME` 等影响进程执行的变量。

参考：`hermes_cli/config.py`、`cli-config.yaml.example`、`tests/tools/test_local_env_blocklist.py`。

## Profile-aware 路径

所有 profile state、logs、db 路径都要通过 profile-aware helper。

- 用 `hermes_constants.get_hermes_home()` 获取当前 profile home。
- 默认 profile、named profile 和 gateway worker 的 home 可能不同。
- 测试会把 `HERMES_HOME` 指到临时目录；直接用 `Path.home() / ".hermes"` 会污染真实用户状态。

参考：`hermes_constants.py`、`hermes_logging.py`、`tests/conftest.py`。

## 打包数据文件

Python 包使用 setuptools：

- `py-modules` 声明根模块：`run_agent`、`model_tools`、`toolsets` 等。
- `packages.find` 包含 `agent`、`tools`、`hermes_cli`、`gateway`、`tui_gateway`、`cron`、`acp_adapter`、`plugins`、`providers`。
- 裸数据目录必须显式加入 `data-files` 或 `package-data`，例如 `locales/*.yaml`、`optional-mcps/*/manifest.yaml`、plugin manifests、dashboard dist。
- 新增 plugin dashboard、locale、catalog manifest 后必须加 packaging 测试。

参考：`pyproject.toml` 的 `[tool.setuptools]`、`[tool.setuptools.data-files]`、`[tool.setuptools.package-data]`。

## 依赖与 extras

依赖策略是安全边界：

- core dependencies 只放每个 session 都要用的库。
- provider/platform/backend 依赖放 extras 或 lazy install。
- `[all]` 不是“安装全部第三方”，只包含无法 lazy-install 的基础能力。
- 对安全修复 pin，要在注释里写清 CVE/issue 和为什么是核心依赖。

反例：为了一个可选平台把重量依赖加进 core，会扩大 fresh install 和供应链风险。

## 版本与锁文件

- 改 `pyproject.toml` 依赖时同步 `uv.lock`。
- 改 Node workspace 依赖时使用 root workspace 的 npm 语义，避免在子包生成孤立 lockfile。
- 测试/构建命令以 package script 为准，不要在 spec 里发明新命令。

参考：root `package.json`、各 workspace `package.json`、`uv.lock`。
