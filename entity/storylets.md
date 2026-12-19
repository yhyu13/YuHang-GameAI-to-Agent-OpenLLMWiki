---
type: entity
category: pattern
aliases: [Storylets, Quality-based Narrative, QBN, 叙事片段]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Storylets / Quality-based Narrative (叙事片段/质量驱动叙事)

### 定义
把叙事内容拆成可组合片段（storylet），每个片段带可用条件（基于世界状态/quality）与效果；系统按当前状态动态决定有哪些片段可播放，而不是线性脚本。

### 核心机制与特征
- 片段 = 前置条件 + 文本/交互 + 状态效果；quality（状态变量）决定解锁与权重。
- 与线性剧情对照：天然可重玩、可响应玩家/世界变化；Emily Short 等大量讨论的 quality-based narrative 核心。
- 对 Agent 的映射：任务/工具/提示片段的最佳实践——按状态可用的"动作/技能/案例库"动态组合；AI 小镇/生成式 agent 中的"记忆触发的行为片段"；agent 的 policy 可以看作 storylet 选择器（何时触发哪段流程）。
- 风险：片段越多越需要防重复、保证最终收束（避免无限支线）。

### 边界与典型误区
- **不是自由生成**：storylets 是结构化、人工/系统预写的内容单元，不是 LLM 每次即兴生成；两者可结合（LLM 生成内容 → 审核后入库为 storylet）。
- **与 AI Director 区别**：Director 调整节奏/参数，storylet 是内容解锁机制。

### 关联实体 (Related Entities)
- 宏观控制: [[entity/ai-director]]
- 状态存储: [[entity/blackboard-architecture]]
- 调度驱动: [[entity/needs-and-schedules]]
