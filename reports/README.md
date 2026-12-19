# YuHang-OpenLLMWiki: 报告与可视化大屏索引

本目录包含 YuHang-OpenLLMWiki 知识库自动化生成的全量回测、规范审计、可视化大屏与派生视图产物：

- **`visual-report.html`**：自包含、离线可用的交互式可视化大屏。包含 2015–2026 全量回测准确率走势图、9 轮详细对比卡片、2027 预测主题矩阵及 wiki-lint 终端审计凭据。可在任意浏览器中直接打开。
- **`derived/architecture/index.html`**：由可选外挂 `skills/wiki-visualize` 生成的架构派生视图，包含知识编译管线图、当前知识拓扑图和卡片摘要。
- **`derived/architecture/architecture.json`**：架构派生视图的机器可读 manifest（节点、状态、引用、source_hash）。
- **`scouting-agent-architecture.md`** 与 **`scouting-graphics-engineering.md`**：本机工程落地探查报告。
- **`walk-forward-predict` 技能**：存放于 `skills/walk-forward-predict/SKILL.md`，定义了全流程时间序列前向滚动回测与预测规范。
