---
type: entity
category: architecture
aliases: [BT, 行为树, Behaviour Tree, 行为树架构]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Behavior Tree (行为树)

### 定义
以树形结构组织复合节点（Sequence/Selector）、装饰器（Decorator）与叶子节点（Condition/Action），由外部 Tick 脉冲驱动、每 tick 返回 Success/Failure/Running 三态的行为决策架构。

### 核心机制与特征
- 三态反馈：Success/Failure 是逻辑终点，Running 允许异步动作跨 tick 继续而不阻塞树。
- 复合节点：Sequence 逻辑与（失败短路、全部成功才成功），Selector 逻辑或/优先级（遇 Success 或 Running 即停）。
- 装饰器：Inverter（成功/失败对调）、RepeatForever（永远 Running）、Retry/Cooldown/Guard。
- Running 语义：复合节点记住当前子节点索引，下一 tick 从断点继续；Selector 每 tick 重评估可实现高优先级抢占。
- 引擎化：UE Behavior Tree 配套 Blackboard、Decorator、Service、Observer Aborts、AIPerception 与 EQS。
- 对 Agent 的映射：确定性执行骨架（每 tick 跑工具、处理重试/回滚/中断）+ LLM 只在 plan/replan 生成树 JSON；已在 [[synthesis/traditional-game-ai-to-agent-hierarchy]] 与 projects/agent-bt-loop-demo 实测。

### 边界与典型误区
- **并非需要 LLM 才能用**：原片 BV18BFKzDETh 的 156.5 秒 TypeScript 实战完全不含 LLM；行为树首先是无状态/确定性执行器。
- **不擅长开放语义**：条件与动作需要预先定义；"理解学生这道题的意思"这类开放语义要交给 LLM，不要写死成树节点。
- **不等于"树越深越智能"**：过深树难以维护；需要规划时应外接 GOAP/HTN/LLM planner，而不是把分支堆进一棵树。
- **典型混淆**：与 FSM 相比是"响应式组合"，与 GOAP/HTN 相比是"执行层而非规划层"。

### 关联实体 (Related Entities)
- 替代/前身: [[entity/finite-state-machine]]
- 规划互补: [[entity/goal-oriented-action-planning]]、[[entity/hierarchical-task-network]]
- 状态共享: [[entity/blackboard-architecture]]
- 环境交互: [[entity/smart-objects]]、[[entity/environment-query-system]]
