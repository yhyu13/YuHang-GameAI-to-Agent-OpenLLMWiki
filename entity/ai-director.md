---
type: entity
category: architecture
aliases: [AI Director, AI 导演, 节奏导演]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# AI Director (AI 导演)

### 定义
位于游戏系统之上的元控制层：持续观测玩家状态与体验曲线，动态调整难度、事件密度、资源投放与节奏，让体验跌宕起伏而非线性；经典案例为 Left 4 Dead 的 AI Director（Valve, GDC 2009）。

### 核心机制与特征
- 观测（玩家血量/进度/紧张度）→ 决策（下一步放什么）→ 修改世界参数/生成事件；目标是体验节奏（Pacing）而非单个 NPC 的局部最优。
- 与局部 AI 分层：Director 管全局节奏/难度，Behavior Tree/Utility 管个体行为。
- 与 Drama Manager 同族：Drama Manager 用规划/搜索调整戏剧弧线；Storylets 用 quality 条件解锁内容片段。
- 对 Agent 的映射：长任务 Agent 的"节奏/预算管理器"——控制子任务粒度、上下文预算、重试上限、何时升级给用户、何时加快/放慢/切换策略；也是 multi-agent 系统里的 orchestrator/scheduler。

### 边界与典型误区
- **不是局部决策器**：Director 不应直接写每个 NPC 的逐 tick 行为；越权会导致不可预测。
- **可解释/可撤销**：Director 的调节需可回放可回滚，否则出问题难定位。
- **在 Agent 中的滥用**：任务很简单时不需要 Director；只有长时程、多阶段、体验/成本敏感的任务才值得。

### 关联实体 (Related Entities)
- 叙事邻居: [[entity/storylets]]
- 局部控制: [[entity/behavior-tree]]
- 共享观测: [[entity/blackboard-architecture]]
