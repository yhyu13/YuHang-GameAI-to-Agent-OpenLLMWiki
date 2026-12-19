---
type: entity
category: architecture
aliases: [HTN, Hierarchical Task Network, 分层任务网络]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Hierarchical Task Network (HTN)

### 定义
把高层复合任务按预定义分解方法（method）逐层展开为原子动作序列的规划范式；游戏 AI 常用它做多步骤任务规划，再交给行为树/执行器执行。

### 核心机制与特征
- 复合任务（compound task）→ method（带条件）→ 子任务/原子任务；偏"知识库式分解"而非状态空间搜索。
- 适合世界交互内容多、任务层级清晰、需要设计师可控计划空间的游戏 NPC。
- 与 BT 混合（AIIDE 2018 HTN+BT）是常见工程路线：HTN 宏观规划 + BT 反应式执行。
- 对 Agent 的映射：LLM 生成/选择 HTN method 或直接输出树 JSON；执行层保持确定性；编译期校验（白名单/深度/节点数）相当于规划合法性检查。

### 边界与典型误区
- **方法覆盖率依赖人工**：未建模的任务组合无法自动发现，需要回退到搜索或 LLM 重规划。
- **与 GOAP 的边界**：HTN 更像"按配方分解"，GOAP 更像"按条件效果搜索"；复杂动态世界要混合。
- **不要把 HTN 当成 prompt 模板**：HTN 的价值在可检验的分解结构，不是文字步骤清单。

### 关联实体 (Related Entities)
- 规划对照: [[entity/goal-oriented-action-planning]]
- 执行层: [[entity/behavior-tree]]
- 偏好评分: [[entity/utility-ai]]
