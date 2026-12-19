---
type: entity
category: architecture
aliases:
  - RAG
  - 检索增强生成
status: solid
created: 2026-12-11
updated: 2026-12-11
---

# 检索增强生成 (Retrieval-Augmented Generation)

### 定义 (Definition)
一种结合外部信息检索机制与生成式大模型的架构范式，通过在推理前动态检索相关知识片段并注入上下文，降低模型参数化记忆负担与幻觉率。

### 核心机制与特征 (Mechanisms & Properties)
- **精准局部注入**：仅将与当前 Query 最相关的 Top-K 片段喂给模型，控制注意力总负载。
- **外部真实凭据锚定**：提供确切溯源链接。

### 关联实体 (Related Entities)
- 对应问题: [[entity/context-rot]]
- 对应问题: [[entity/epistemic-drift]]
