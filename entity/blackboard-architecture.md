---
type: entity
category: architecture
aliases: [Blackboard, 黑板架构, 共享黑板]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Blackboard Architecture (黑板架构)

### 定义
多个模块（感知、行为、规划、专家）通过一块共享数据区（黑板）读写事实与中间结果来协作的架构；在游戏 AI 中常作为 Behavior Tree / 规划器 / 感知系统的共享状态与通信中心。

### 核心机制与特征
- 共享键值/事实库：World State、TargetActor、LastKnownLocation、黑板键（Blackboard Keys）。
- 模块解耦：知识源（knowledge sources）各自读写黑板，不直接相互调用；变化可触发事件/重评估。
- 与 BT 的关系：UE Behavior Tree 节点的参数读写黑板键，Service 定时更新黑板，Decorator/Condition 读黑板条件。
- 对 Agent 的映射：Agent 的 Working Memory / session state / scratchpad / task state；统一状态层让工具解耦、可审计、可快照回滚（我们的 demo 在 tick 异常时同时恢复黑板快照与树状态）。
- 风险：黑板键命名与保留键管理不当会导致状态污染（如 LLM 生成的树写 `store_as:"hp"` 覆盖核心状态）。

### 边界与典型误区
- **黑板不是聊天记录**：把对话原文无限追加进黑板会导致上下文腐烂；需要结构化、有保留策略、有快照。
- **无锁并发**：多 agent 共享黑板时需明确所有权与冲突策略（single-writer 或锁）。
- **不等于"记忆系统"**：黑板通常是工作态/短期状态；长期记忆与 reflection 属于另一层（如 Generative Agents 的 memory stream）。

### 关联实体 (Related Entities)
- 消费者: [[entity/behavior-tree]]
- 输入源: [[entity/perception-system]]
- 长期对照: [[entity/ai-director]]
