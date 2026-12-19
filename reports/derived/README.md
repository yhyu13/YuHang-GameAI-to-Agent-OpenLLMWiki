# Derived Views（只读派生视图）

本目录存放由可选外挂 `skills/wiki-visualize` 生成的派生视图。

- **`architecture/index.html`**：自包含架构派生视图（知识编译管线 + 当前知识拓扑图 + 卡片摘要）。
- **`architecture/architecture.json`**：机器可读 manifest，包含节点、状态、引用、计数与 `source_hash`。

规则：

1. 本目录产物不是事实源；修改知识请改 `entity/`、`synthesis/`、`conclusion/` 后重新生成。
2. 禁止将派生数据自动写回 canonical 卡片或 `raw/`。
3. canonical 变更后运行 `npm run visualize:architecture:check` 可检查视图是否过期。
4. `graphify` 目录目前仅为占位说明，见 `skills/wiki-visualize/adapters/graphify/README.md`。
