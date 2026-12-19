---
type: conclusion
claim: "行为树宜作 Agent 的确定性执行骨架，LLM 只在规划或重规划时介入"
status: solid
confidence: high-inference
evidence_sources:
  - "[[raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L20]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L16-L21]]"
related_entities:
  - "[[entity/behavior-tree]]"
  - "[[entity/goal-oriented-action-planning]]"
  - "[[entity/utility-ai]]"
falsification_condition: "若在真实多工具长任务中，每 tick 调用 LLM 的简单 ReAct 循环在可靠性、成本与恢复力上都不劣于（甚至优于）BT 骨架方案，此结论失效。"
strongest_dissent: "现代 LLM 工具调用能力与长上下文已很强，原生 ReAct 循环加简单重试可能足够；引入 BT 运行时与 plan JSON 编译器会增加一层需要维护的框架，团队若无确定性/审计/抢占需求，收益可能不抵成本。"
updated: 2026-12-19
---

# 行为树宜作 Agent 的确定性执行骨架

### 核心主张声明 (Claim Statement)
行为树应作为 Agent 的确定性执行骨架（每 tick 跑工具、处理 Running/重试/抢占/回滚），LLM 只在初始规划与重规划时输出结构化计划；不要在每一个 tick 调用 LLM。

### 论证链条 (Chain of Reasoning)
1. **经验现象 (Observation)**：原片 BV18BFKzDETh 的最小行为树（三态 + Tick + Sequence/Selector + 装饰器）能与 LLM 完全解耦；我们的 agent-bt-loop-demo 用确定性工具循环跑通多工具、瞬时失败重试、异常回滚、测试失败触发 replan 热替换与中断抢占，32 项断言通过。
2. **机制演绎 (Deduction)**：LLM 输出自由计划每步重新推理会带来延迟/成本/脏状态不可恢复；BT 的 Running/Selector 重评估/Retry/last_known_good 天然覆盖这些故障面，且 LLM 只生成 plan JSON 时可用白名单/深度/节点数校验。
3. **备选解释排除 (Alternative Rejection)**：纯 ReAct 循环也能通过"多试几次/再问一次 LLM"处理失败，但其状态恢复、抢占与成本上界依赖提示词，不是可机械验证的运行时契约。

### 证伪条件与失效边界 (Falsification Boundary)
单步、无状态、无多工具的问答/翻译/分类不需要 BT；如果任务高度开放（开放式研究、创意写作），把步骤写死成树会适得其反，此时 BT 只适合作为最外层护栏（预算/中断/验收）。

### 铁人反方论据 (Steel-man Counter-Argument)
框架原生工具循环 + LLM 自纠错 + 简单重试在快速原型中迭代更快；BT 的 plan JSON 编译与状态快照增加代码量与学习成本，且 LLM 生成树的质量仍受 planner 能力限制。

### 采纳代价与代偿 (Cost & Trade-offs)
需实现并维护 Runtime（状态机式复合节点、快照回滚、热替换校验）；换来的是可回放审计、成本上界（LLM 仅 plan/replan）与可测试失败恢复路径。
