---
type: conclusion
claim: "传统游戏 AI 向 Agent 的迁移须按任务结构选择性进行"
status: solid
confidence: high-inference
evidence_sources:
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L8-L10]]"
related_entities:
  - "[[entity/behavior-tree]]"
  - "[[entity/smart-objects]]"
  - "[[entity/utility-ai]]"
  - "[[entity/ai-director]]"
falsification_condition: "若出现一种统一架构能在不增加复杂度的情况下同时服务开放创意任务与严格多工具长任务，且无需按任务选型，则此结论的选型条件被削弱。"
strongest_dissent: "既然游戏 AI 已发展出混合架构（BT+GOAP+Utility），Agent 也应直接采用全栈混合，不必按任务裁剪；选择性迁移会让系统碎片化。"
updated: 2026-12-19
---

# 传统游戏 AI 向 Agent 的迁移须按任务结构选择性进行

### 核心主张声明 (Claim Statement)
不是所有传统游戏 AI 都适合每个 Agent：应按"步骤可枚举、跨 tick 异步、失败恢复、中断抢占"等任务特征打分选择 BT/FSM/Utility/GOAP，开放创意类任务不要强套行为树。

### 论证链条 (Chain of Reasoning)
1. **经验现象 (Observation)**：我们的能力矩阵把长任务研究、代码循环、浏览器自动化评为 9/10 最适合；数学辅导 6/10 混合；创意写作/单次问答 1/10 不适合；GUI 插件/自动化也类似。
2. **机制演绎 (Deduction)**：BT 的价值来自确定性执行、Running 跨 tick 与抢占；如果任务没有这些需求，它的结构成本（拆分节点、显式状态、JSON 校验）大于收益。
3. **备选解释排除 (Alternative Rejection)**：同类任务中"看起来用了 BT"并不等于收益；需要在有失败恢复/抢占的真实场景中对比纯 ReAct 循环。

### 证伪条件与失效边界 (Falsification Boundary)
本结论基于有限场景（3 个 demo + 若干文献）的工程判断，置信度 high-inference 而非 benchmark 实测；当有大规模对照实验数据时应重新校准打分。

### 铁人反方论据 (Steel-man Counter-Argument)
统一用 BT 骨架（即使简单任务）可以降低团队心智负担与架构切换成本；"选择性迁移"可能导致每个项目重新造轮子。

### 采纳代价与代偿 (Cost & Trade-offs)
需要团队维护一份选型 checklist 与轻量模板；换来的是避免对简单问答/创意任务过度工程化，并把复杂度集中投向真正需要可靠性的长任务。
