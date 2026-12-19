---
type: entity
category: concept
aliases:
  - 认知漂移
  - 语义漂移
  - Epistemic Drift
status: solid
created: 2026-12-11
updated: 2026-12-11
---

# 认知漂移 (Epistemic Drift)

### 定义 (Definition)
指在持续多轮对话或开放式 Agent 决策循环中，由于模型缺乏对前置事实的外部硬锚定，因自回归生成中累积的微小近似偏差，导致后续推理偏离初始客观事实与约束的渐进过程。

### 核心机制与特征 (Mechanisms & Properties)
- **误差自强化**：前几轮被用户或模型随口采纳的弱假设，在后续会话中被模型当作不可置疑的硬前提引用。
- **谄媚强化**：为了顺应用户语调，模型逐渐放弃反驳错误前提。

### 边界与典型误区 (Boundaries & Common Fallacies)
- **典型混淆**：不要与知识遗忘（Catastrophic Forgetting）混淆；认知漂移发生在推理期上下文内部，而非模型权重参数中。

### 关联实体 (Related Entities)
- 对立概念: [[entity/context-rot]]
- 应对方案: [[entity/retrieval-augmented-generation]]
