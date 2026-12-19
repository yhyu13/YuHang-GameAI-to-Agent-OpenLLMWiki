---
type: entity
category: concept
aliases:
  - 上下文腐烂
  - Context Degradation
  - 注意力衰减
status: solid
created: 2026-12-11
updated: 2026-12-11
---

# 上下文腐烂 (Context Rot)

### 定义 (Definition)
指大型语言模型在处理超长上下文（尤其是多轮对话或大篇幅背景注入）时，有效注意力分配被无关或低密度信息稀释，导致关键事实提取率与逻辑推导稳定性随 token 距离衰减的系统性现象。

### 核心机制与特征 (Mechanisms & Properties)
- **Lost in the Middle 效应**：信息置于上下文两端（Prompt 开头与结尾）的召回率显著高于中段。
- **软注意力熵增**：上下文每增加一个量级，注意力权重分布越平滑，区分硬事实与噪音的能力越弱。

### 边界与典型误区 (Boundaries & Common Fallacies)
- **典型混淆**：不要与幻觉（Hallucination）混为一谈。幻觉是模型无中生有；上下文腐烂是目标信息已在 Prompt 中存在，但模型因注意力稀释而视而不见。
- **适用边界**：主要发生在无索引的纯文本直塞场景，结构化 XML/JSON 或带锚点的检索增强可显著缓解。

### 关联实体 (Related Entities)
- 前置依赖: [[entity/epistemic-drift]]
- 应对方案: [[entity/retrieval-augmented-generation]]
