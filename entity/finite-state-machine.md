---
type: entity
category: concept
aliases: [FSM, 有限状态机, 状态机]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Finite State Machine (有限状态机)

### 定义
用有限个状态与状态间转换规则描述行为的模型：任一时刻对象只处于一个状态，事件/条件触发转换并执行对应动作。

### 核心机制与特征
- 状态（state）、事件（event）、转换（transition）、动作（action）四要素；实现简单、可读、易调试。
- 适合：少量互斥状态、明确的状态迁移（巡逻/警戒/战斗/死亡）、原型期行为。
- 游戏 AI 中的经典用法：NPC 状态机、敌人 AI 生命周期；状态可嵌套成 HFSM 以控制组合爆炸。
- 对现代 Agent 的映射：agent loop 里的显式状态字段（planning / acting / waiting / recovering）、工单/审批流的有限状态；也是 Behavior Tree 节点与 Workflow 的底层心智模型。

### 边界与典型误区
- **状态爆炸**：状态与转换数量随行为组合迅速膨胀，跨状态复用逻辑困难（进入/退出状态重复代码）。
- **与 Behavior Tree 混淆**：FSM 按"当前状态+事件"转换，BT 按"每 tick 从根重新评估"；需要抢占与模块化复用时应选 BT，而不是硬塞进 FSM。
- **与工作流/DAG 混淆**：FSM 有环与状态记忆，DAG 只表达一次性依赖顺序。

### 关联实体 (Related Entities)
- 演进替代: [[entity/behavior-tree]]
- 规划对照: [[entity/goal-oriented-action-planning]]
- 结构化事件: [[entity/perception-system]]
