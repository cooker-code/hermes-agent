# Errors

Command failures and integration errors.

---

## [ERR-20260710-004] pathlib-double-star

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
`Path.glob("directory/**")` 不会直接枚举目录内文件，Spec area 校验需要显式 `rglob`。

### Error
```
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

## [ERR-20260710-003] dynamic-import-dataclass

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
通过 `module_from_spec()` 动态加载但未注册到 `sys.modules` 时，Python 3.11 dataclass 类型解析失败。

### Error
```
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

## [ERR-20260710-002] pytest-runtime

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: pending
**Area**: tests

### Summary
系统 `python3` 指向 Python 3.14 且未安装 pytest，仓库测试应使用 Hermes 共享 venv。

### Error
```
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

## [ERR-20260710-001] python-command

**Logged**: 2026-07-10T00:00:00+08:00
**Priority**: low
**Status**: pending
**Area**: docs

### Summary
仓库环境没有裸 `python` 命令，辅助状态读取应使用 `.venv/bin/python` 或 `python3`。

### Error
```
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
