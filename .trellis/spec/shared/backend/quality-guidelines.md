# 质量规范

验证命令：

```bash
npm run typecheck --workspace apps/shared
```

改 shared 后还要跑至少一个 consumer 的 typecheck：

```bash
npm run typecheck --workspace apps/desktop
npm run typecheck --workspace web
```

不要只验证 shared 自己；transport contract 破坏通常在 consumer 侧暴露。
