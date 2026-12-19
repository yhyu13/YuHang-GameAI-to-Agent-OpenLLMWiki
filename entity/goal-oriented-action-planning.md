---
type: entity
category: architecture
aliases: [GOAP, Goal-Oriented Action Planning, 目标导向动作规划]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Goal-Oriented Action Planning (GOAP)

### 定义
在运行时根据当前世界状态与目标状态，用带前置条件（precondition）与效果（effect）的动作库搜索出一条动作序列的规划架构；代表作为 F.E.A.R.（Jeff Orkin, GDC 2006）。

### 核心机制与特征
- 动作 = 前置条件 + 效果 + 代价；规划器用前向/后向搜索把动作组合成计划以达成目标。
- 行为由规划产生，而非枚举所有状态转换；小队/个体战术可以 emergent 涌现。
- 规划失败时可重新规划；常与 BT/Selector 混合：BT 管即时反应与执行，GOAP 管目标分解与战术重规划。
- 对 Agent 的映射：工具就是动作（带前置条件/效果声明），LLM/符号规划器在 plan/replan 时组合工具调用序列；"用工具目录做 schema 校验"即动作合法性约束。

### 边界与典型误区
- **搜索开销**：动作库变大后搜索成本上升；需抽象层级、代价剪枝或缓存。
- **不是"LLM 的替代品"**：GOAP 处理封闭状态符号，开放世界语义仍需 LLM/感知转换；反过来纯 LLM 计划缺少可验证前置条件时容易幻觉，二者可混合。
- **与 HTN 混淆**：GOAP 从目标状态反向/正向搜索动作效果；HTN 靠预定义任务分解方法，不做状态空间搜索。

### 关联实体 (Related Entities)
- 直接对手: [[entity/hierarchical-task-network]]
- 执行搭档: [[entity/behavior-tree]]
- 分值打分对照: [[entity/utility-ai]]
