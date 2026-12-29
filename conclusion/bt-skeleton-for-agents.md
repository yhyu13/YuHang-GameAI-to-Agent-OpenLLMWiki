---
type: conclusion
claim: "确定性 Mock 基准下，步骤可枚举多工具故障与预算受限流程以 BT 作执行骨架、仅规划或重规划调 LLM 优于无快照纯 ReAct"
status: conditional
confidence: high-inference
scope_boundary: "仅在步骤可枚举、含多步多工具协同、跨 tick 异步执行（Running）、瞬时失败重试（Retry(3)）、进程内故障快照回滚（Runtime 回滚）、用户中断优先级重评估（Selector 每 tick 无 LLM 检查）或严格调用预算（如 llm_call_budget=6）的任务结构中成立，实测锚定于确定性 Mock LLM 受控基准（固定种子 20261220，70 次运行：BT 通过率 35/35 vs 无快照纯 ReAct 25/35，总调用减少 77.1%）与本地 agent-bt-loop-demo（32 项断言）。严格排除与边界：(1) 排除单步无状态短问答、单次翻译与事实分类（Token proxy 公式下 BT 初始树 DSL 计划开销 520 高于单步 ReAct 的 240，引入外部 BT 编译徒增不必要开销），以及开放创意写作、陪伴聊天和纯静态固定 DAG；(2) 无快照纯 ReAct 在 happy_path、瞬时失败、测试失败重规划、用户中断（同为 3 tick）与持续失败 5 类场景中亦 5/5 通过，且 BT tick 数不等同于墙钟延迟（长循环中 BT 12 tick vs ReAct 6 tick）；(3) Runtime 回滚仅覆盖进程内内存态，不自动撤销文件写入、HTTP 或数据库等外部 I/O 副作用；(4) 尚未在真实 LLM（树 JSON 编译失败率、真实 API 前缀缓存计费）及带 checkpoint/取消令牌的现代 ReAct 基线下复测。"
evidence_sources:
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L16-L20]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L32-L33]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L176]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L16-L21]]"
evidence_hashes:
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L16-L20:3d3f28ff22f271bff9ac3a27729ccb560c9159c523e65ac9262be7a859b7b431"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L32-L33:495df775b127c0a003286a4c9e53af56102150ce6d6d086180ffba660d88e597"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166:d287862e0037a286e7e00bb28bbc5a9865ce6be5d72756943bf89932843591e1"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L176:e6461d8f2f3c1cde31d67a059df144ab44893de114dbea0c9b90ad91ce5030e3"
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22:8e37094a75f166a79391e8833597b350f1708ac8c5e26eabb0215348e58a76da"
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28:c9eb552c27533456822e701d8adcee7905d11ef9325ba822ad0cb131bbfde92d"
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L16-L21:38f6248c97bef3d1cd0f61c9ccb496c2689d043b0220e058bc647efc78a629df"
related_entities:
  - "[[entity/behavior-tree]]"
  - "[[entity/goal-oriented-action-planning]]"
  - "[[entity/utility-ai]]"
falsification_condition: "在共享相同工具集、故障注入与成本约束的真实 LLM 多工具长流程对照实验中，若带轻量重试、状态 checkpoint 与取消令牌的现代 ReAct 循环在工具崩溃后的干净状态验收率、真实 API 账单成本、墙钟延迟与中断响应上均不劣于（或优于）BT 执行骨架方案，则此条件性结论失效。"
strongest_dissent: "现代 LLM 原生工具调用配合框架层轻量重试、状态 checkpoint 与前缀缓存（Prompt Caching）即可低成本处理多步任务；引入 BT 运行时与树 DSL 编译器不仅增加框架维护成本，还在真实模型下引入前期计划 JSON 编译失败与结构僵化风险，在无严格确定性回放或内存回滚需求的场景中收益未必抵消复杂度。"
debate_ref: "debates/bt-skeleton-for-agents.md"
updated: 2026-12-29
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

### 三席辩论裁决摘要 (Pro-Forum Tribunal Verdict)
- **裁决状态**: `conditional` (`epistemic_zone: truth_core`, `confidence: high-inference`)
- **适用边界 (scope_boundary`)**: 仅在步骤可枚举、含多步多工具协同、跨 tick 异步执行（Running）、瞬时失败重试（Retry(3)）、进程内故障快照回滚（Runtime 回滚）、用户中断优先级重评估（Selector 每 tick 无 LLM 检查）或严格调用预算（如 llm_call_budget=6）的任务结构中成立，实测锚定于确定性 Mock LLM 受控基准（固定种子 20261220，70 次运行：BT 通过率 35/35 vs 无快照纯 ReAct 25/35，总调用减少 77.1%）与本地 agent-bt-loop-demo（32 项断言）。严格排除与边界：(1) 排除单步无状态短问答、单次翻译与事实分类（Token proxy 公式下 BT 初始树 DSL 计划开销 520 高于单步 ReAct 的 240，引入外部 BT 编译徒增不必要开销），以及开放创意写作、陪伴聊天和纯静态固定 DAG；(2) 无快照纯 ReAct 在 happy_path、瞬时失败、测试失败重规划、用户中断（同为 3 tick）与持续失败 5 类场景中亦 5/5 通过，且 BT tick 数不等同于墙钟延迟（长循环中 BT 12 tick vs ReAct 6 tick）；(3) Runtime 回滚仅覆盖进程内内存态，不自动撤销文件写入、HTTP 或数据库等外部 I/O 副作用；(4) 尚未在真实 LLM（树 JSON 编译失败率、真实 API 前缀缓存计费）及带 checkpoint/取消令牌的现代 ReAct 基线下复测。
- **辩论回执**: [[debates/bt-skeleton-for-agents.md]]
- **裁决理由**: 依据司法四律裁定：(1) 按第一律剔除原卡错配引用 raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L20（IND-01：该视频仅讲纯游戏 CombatAI 定时器循环，同文件第 26 行明确警告“不包含任何 LLM/Jev 内容……不能误记成原片观点”），保留有效基础文献（traditional-game-ai-sources.md#L16-L21）与本地实现记录（session.md#L17-L22），并补入 70 次受控基准核心证据（benchmarks.md#L16-L20、#L32-L33、#L166、#L170-L176）；(2) 按第二律，IND-01、IND-02（原卡遗漏纯 ReAct 在 5/7 场景同样 100% 通过、tick 不等于墙钟延迟、回滚仅限内存态、单步开销倒挂 520>240 等反证）与 IND-03（原卡及辩护方标题主张未显式限定“确定性 Mock 基准”与“对比无快照纯 ReAct”）均成立，严格禁止裁定 verified；(3) 鉴于受控基准在步骤可枚举多工具崩溃回滚与调用预算受限场景下确有可复现的机制性收益，裁定降级为 conditional（high-inference），并在标题主张与适用边界中显式锁定 Mock 基准、多步异步恢复/回滚适用域及单步无状态短问答排除域。
