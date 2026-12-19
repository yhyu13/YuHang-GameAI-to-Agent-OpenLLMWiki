---
type: synthesis
topic: "传统游戏 AI 决策四范式如何映射到现代 Agent 的分层控制"
entities:
  - "[[entity/finite-state-machine]]"
  - "[[entity/behavior-tree]]"
  - "[[entity/goal-oriented-action-planning]]"
  - "[[entity/hierarchical-task-network]]"
  - "[[entity/utility-ai]]"
  - "[[entity/ai-director]]"
status: solid
updated: 2026-12-19
---

# 传统游戏 AI 决策范式 → Agent 分层控制

### 核心张力与权衡 (Core Tension & Trade-offs)
- 确定性执行（可检查、可回滚、低延迟） vs 开放语义规划（LLM 能理解自然语言、跨领域推理）：单一范式无法同时满足。
- 设计师控制/可预测性 vs 行为涌现/细微差异：FSM 可预测但状态爆炸；Utility 细腻但难解释；GOAP/HTN 能规划但依赖符号化世界。

### 交互动力学分析 (Interaction Dynamics)
- FSM 是最小状态机，适合少量互斥状态；行为组合一多就状态爆炸 → 演化出 Behavior Tree 的模块化/响应式组合。
- BT 解决"每 tick 怎么执行与抢占"，但不解决"目标怎么来、步骤怎么规划"；GOAP/HTN 补规划层，LLM 进一步补开放语义的目标拆解与重规划（见 projects/behavior-tree-llm-BV18BFKzDETh 和 projects/agent-bt-loop-demo）。
- Utility AI 把 Selector 的二元条件升级为连续打分；EQS 把环境打分从行为树中拆出。
- AI Director 作为元控制层调节节奏与全局参数，对应 Agent 的 orchestrator / 预算管理员。

### 模式矩阵 / 方案对比 (Matrix & Comparative Analysis)
| 维度 | FSM | Behavior Tree | GOAP / HTN | Utility AI |
| --- | --- | --- | --- | --- |
| 适合层 | 状态流转 | 执行骨架/反应式 | 目标规划/任务分解 | 优先级/细粒度选择 |
| 每 tick 重评估 | 否（事件驱动） | 是（可抢占） | 仅规划时 | 是（连续评分） |
| 可解释性 | 高 | 高 | 中（搜索过程） | 中（权重/曲线） |
| Agent 落点 | 工单/会话状态 | 工具循环、重试/回滚/中断 | LLM plan/replan、工具编排 | 路由、风险/优先级打分 |

### 衍生原子推论 (Derived Conclusions)
- [[conclusion/bt-skeleton-for-agents]]
- [[conclusion/selective-transfer-not-wholesale]]
