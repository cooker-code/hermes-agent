# 类型安全

## 类型契约

JSON-RPC event 必须先经 decoder/类型收窄，例如 `asGatewayEvent`，不要在渲染层重复 cast payload。

## 规则

- 公共 props 和共享对象 shape 优先用 `interface`。
- 对外 payload 先定义类型，再写 mapper/decoder。
- `unknown` 在边界处收窄；不要在组件深处多次 `as`。
- string literal 状态使用 union 或集中常量，不在多处硬编码。
- 表驱动优先于长 if/else，尤其是 route、command、status、surface 映射。

## 避免

- 从后端 JSON 直接传到 UI。
- 多个文件重复定义同一 payload 字段含义。
- 为了过 typecheck 使用 `any` 扩散到调用方。
