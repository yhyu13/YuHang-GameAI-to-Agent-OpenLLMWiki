---
type: entity
category: architecture
aliases: [EQS, Environment Query System, 环境查询系统]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Environment Query System (EQS)

### 定义
Unreal Engine 的空间/环境查询与打分框架：用 Query（生成器 + 测试/评分）在环境中找出满足条件的最优位置或对象，并把结果写入 Blackboard 供行为树使用。

### 核心机制与特征
- Generator 产生候选点/对象（网格、圆环、Actor 集合）；Test 按距离、视线、覆盖、代价等打分过滤；Score 汇总排序。
- 把"去哪里/选哪个"的环境评估从行为树节点中拆出来，独立查询可复用可调参。
- 与感知、黑板、行为树组成完整链路：AIPerception 感知 → 黑板存储 → EQS 采样打分 → BT MoveTo/执行。
- 对 Agent 的映射：agent 的环境选择（选哪个文件/哪个分支/哪个工具/哪个模型路由）可用类似打分器实现；把候选评估从 LLM 提示词里移到确定性、可审计的评分器；这与 Jev Score / Utility AI 同构。

### 边界与典型误区
- **EQS 不是通用规划器**：它解决"在给定候选集里选点/选对象"，不解决长程目标分解（那是 GOAP/HTN/LLM planner）。
- **过度打分**：候选集很大时计算成本高；需缓存/分桶/采样。
- **与 Utility AI 边界**：EQS 面向空间/环境查询，Utility AI 面向行为选择，但评分思想可以共用。

### 关联实体 (Related Entities)
- 打分思想: [[entity/utility-ai]]
- 使用方: [[entity/behavior-tree]]
- 输入: [[entity/perception-system]]
- 环境槽位: [[entity/smart-terrain]]
