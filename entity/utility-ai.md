---
type: entity
category: architecture
aliases: [Utility AI, Utility Theory, 效用 AI, IAUS, 无限轴效用系统]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Utility AI (效用 AI)

### 定义
用连续评分函数（utility curve）对多个候选行为/选项打分并选最高分（或加权随机）的决策方式；把"二元条件判断"升级为"带权重与曲线的偏好选择"。

### 核心机制与特征
- 每个考虑项（consideration）把世界状态映射为归一化分数，经曲线调整后组合成行为效用值。
- Dave Mark 的 Infinite Axis Utility System（IAUS）扩展为多轴评分、补偿/加权组合，常与 HFSM 搭配。
- 游戏价值：细微行为差异（血量 30% vs 70% 的撤退倾向不同）、平滑过渡、设计师可调曲线。
- 对 Agent 的映射：Jev 式 Score/Choice 节点、路由/工具选择评分（置信度、成本、延迟、风险）、任务的"优先级"不再是 if-else 而是打分；能自然支持动态优先级漂移。

### 边界与典型误区
- **调参成本**：曲线与权重需要大量调优，解释性弱于明确规则；需日志与离线回放。
- **不是所有问题都能打分**：开放语义理解、创造性生成不应压成一个分数；只适合可量化的候选比较。
- **与概率模型区分**：Utility 是确定性打分（可加噪声），不自动等于 RL 学习策略。

### 关联实体 (Related Entities)
- 选择执行: [[entity/behavior-tree]]
- 目标规划: [[entity/goal-oriented-action-planning]]
- 动态环境打分: [[entity/environment-query-system]]
