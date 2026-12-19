---
type: synthesis
topic: "感知-黑板-导演/叙事：让 Agent 从'能动'到'生动可审计'"
entities:
  - "[[entity/perception-system]]"
  - "[[entity/blackboard-architecture]]"
  - "[[entity/ai-director]]"
  - "[[entity/storylets]]"
  - "[[entity/needs-and-schedules]]"
status: provisional
updated: 2026-12-19
---

# 感知 → 黑板 → 导演/叙事：Agent 的状态与节奏

### 核心张力与权衡 (Core Tension & Trade-offs)
- 实时反应 vs 长程节奏：局部 AI 每 tick 只看眼前；导演层需要跨阶段观测并调节节奏，但过度干预会让系统不可预测。
- 信息丰富 vs 上下文预算：黑板/记忆越全越"生动"，但 agent 上下文有限；必须做结构化、时效与衰减（类似感知遗忘）。

### 交互动力学分析 (Interaction Dynamics)
- 感知把刺激（工具结果、用户消息、环境变化、测试失败）写成带来源/时效的黑板事实；黑板驱动 Behavior Tree 重评估与抢占。
- AI Director（Left 4 Dead）观测玩家体验曲线动态调整事件密度；映射到 Agent：orchestrator 管理任务节奏、重试预算、上下文压缩与升级给用户的时机。
- Storylets/quality-based narrative 用状态质量解锁内容片段；映射：按状态可用的技能/案例/片段库，LLM 生成需经审核后沉淀为片段。
- Needs/Schedules（The Sims）提供驱动力的衰减与回收；映射：持续守护任务（安全、预算、健康检查、反思）与周期性调度。

### 模式矩阵 / 方案对比 (Matrix & Comparative Analysis)
| 层 | 游戏 AI 原语 | Agent 对应 |
| --- | --- | --- |
| 感知 | AIPerception stimulus | 工具输出/环境变化归一化 + 时效 |
| 状态 | Blackboard | Working memory / session state / snapshot |
| 节奏 | AI Director | Orchestrator / 预算与重试治理 |
| 内容解锁 | Storylets / QBN | 按状态可用技能/片段库 |
| 驱动 | Needs & Schedules | 守护任务 / heartbeat / 自检 |

### 衍生原子推论 (Derived Conclusions)
- [[conclusion/perception-blackboard-agent-state]]
- [[conclusion/agent-believability-under-constraints]]
