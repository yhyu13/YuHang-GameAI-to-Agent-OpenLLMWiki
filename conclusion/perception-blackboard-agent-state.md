---
type: conclusion
claim: "Agent 应像游戏 AI 一样分离感知、黑板与规划执行三层"
status: solid
confidence: high-inference
evidence_sources:
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22]]"
  - "[[raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16]]"
related_entities:
  - "[[entity/perception-system]]"
  - "[[entity/blackboard-architecture]]"
  - "[[entity/behavior-tree]]"
  - "[[entity/ai-director]]"
falsification_condition: "若把所有观察直接塞进对话历史（无结构化黑板与合作规范）在长时多工具任务中仍具备同等可恢复性与可审计性，且无上下文/状态污染问题，此结论失效。"
strongest_dissent: "现代 Agent 的上下文窗口足够大，直接把工具输出和对话放在 messages 数组就是最简单的状态管理；额外的黑板/感知分层是传统游戏 AI 的历史包袱，增加同步与一致性成本。"
updated: 2026-12-19
---

# Agent 应分离感知、黑板与规划执行三层

### 核心主张声明 (Claim Statement)
Agent 工程应借鉴游戏 AI 的分层：感知层把工具结果/环境/用户输入归一化为带来源与时效的事实，黑板层保存结构化工作态与快照，规划执行层只读写黑板而不直接互相耦合。

### 论证链条 (Chain of Reasoning)
1. **经验现象 (Observation)**：UE 侧 AIPerception 产生刺激写 Blackboard，Behavior Tree 与 EQS 只读写黑板；我们的 agent-bt-loop-demo 在 tick 异常时同时恢复黑板快照与树索引，证明了"状态外置+快照回滚"的可实现性。
2. **机制演绎 (Deduction)**：若观察只以自然语言堆积在对话里，重试/回滚/多 agent 共享/时效判断都退化为解析文本；结构化黑板让保留键保护、校验与回滚成为机械操作。
3. **备选解释排除 (Alternative Rejection)**：上下文大并不意味着适合做状态机；上下文腐烂与不可回滚是已知问题（参见本仓库外部资料与前一项目评审记录）。

### 证伪条件与失效边界 (Falsification Boundary)
一次性单步问答、无状态短对话不需要黑板；但只要有跨 tick 异步、失败恢复、多工具或审计需求，分层就有明显收益。

### 铁人反方论据 (Steel-man Counter-Argument)
黑板层与对话 messages 容易形成两套真相，需要同步策略；小项目直接维护一个结构化 JSON state 即可，不必引入完整感知/黑板/执行三层名词。

### 采纳代价与代偿 (Cost & Trade-offs)
需要定义黑板 schema、保留键与保留策略、快照回滚机制；换来的是可测试的失败恢复、可审计轨迹和上下文预算控制。
