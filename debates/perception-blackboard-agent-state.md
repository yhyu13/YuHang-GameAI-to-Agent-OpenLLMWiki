---
type: debate_receipt
target_card: "conclusion/perception-blackboard-agent-state"
verdict_status: conditional
epistemic_zone: truth_core
counsel_run_id: "35bf55dc-81a7-4910-82e2-741a067726e0"
counsel_model: "gemini-4-carbon-high (pro)"
counsel_trace: "debates/traces/session-traces.zip#counsel--35bf55dc-81a7-4910-82e2-741a067726e0.transcript.jsonl"
prosecutor_run_id: "90f2d452-0a47-4844-a77a-9590f4e677e3"
prosecutor_model: "gemini-4-carbon-high (pro)"
prosecutor_trace: "debates/traces/session-traces.zip#prosecutor--90f2d452-0a47-4844-a77a-9590f4e677e3.transcript.jsonl"
judge_run_id: "b0a67438-09f8-4bc4-acfb-3d0eb69f090c"
judge_model: "gemini-4-carbon-high (pro)"
judge_trace: "debates/traces/session-traces.zip#judge--b0a67438-09f8-4bc4-acfb-3d0eb69f090c.transcript.jsonl"
updated: 2026-12-29
---

# Pro-Forum Debate Receipt — `conclusion/perception-blackboard-agent-state`

- **Verdict Status**: `conditional` (`epistemic_zone: truth_core`, `assertable: true`)
- **Seat 1 (Counsel)**: `35bf55dc-81a7-4910-82e2-741a067726e0` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#counsel--35bf55dc-81a7-4910-82e2-741a067726e0.transcript.jsonl`
- **Seat 2 (Prosecutor)**: `90f2d452-0a47-4844-a77a-9590f4e677e3` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#prosecutor--90f2d452-0a47-4844-a77a-9590f4e677e3.transcript.jsonl`
- **Seat 3 (Epistemic Judge)**: `b0a67438-09f8-4bc4-acfb-3d0eb69f090c` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#judge--b0a67438-09f8-4bc4-acfb-3d0eb69f090c.transcript.jsonl`

## 1. Seat 1 — Counsel Brief & Entailment Map

- **Proposed Claim**: 在需故障恢复的多工具流程中，借鉴游戏 AI 将结构化内存黑板与 BT 执行解耦并同步快照回滚，可消除工具崩溃残留的内存脏状态
- **Epistemic Kind**: `conditional_rule` (recommended: `conditional`)
- **Proposed Scope Boundary**: 实测证据仅覆盖确定性 Mock LLM 多工具故障恢复场景（bench.py 之 tool_crash 场景 10 次运行及 agent-bt-loop-demo 32 项检查）中的“进程内结构化 Blackboard 工作态 + BT 执行树”解耦与快照回滚（回滚时须同时恢复黑板快照并 reset 根树与 last_known_good 节点索引，防止 Sequence._idx 跳过已回滚步骤）。严格排除与边界：(1) 独立“感知层（带来源与时效归一化）”在 raw/ 中仅具 Unreal Engine AIPerception+Blackboard+EQS 官方文档摘要级架构类比，无 Agent 侧独立消融实验（原卡旧引用 BV18BFKzDETh 视频仅讲最小 BT 节点，不含感知或黑板，已剔除并重锚定）；(2) 快照回滚仅恢复内存态（如清除 scratch=dirty），不自动撤销文件写入、HTTP 或数据库等外部副作用；(3) 未与带 JSON checkpoint 的现代 ReAct 框架或真实长上下文 LLM messages 做实测对照；(4) 排除单次无状态问答、翻译、分类及短陪伴对话（外置黑板与树协议增加额外 schema 与初始计划开销）。
- **Falsification Condition**: 在含工具异常崩溃与干净工作态验收的多工具真实 LLM 任务中，若仅依赖对话历史 messages（或不拆分黑板与执行树的单层轻量状态）在无脏状态恢复率、可回放审计性与上下文成本上均不劣于外置黑板加执行树同步回滚方案，则此条件性结论失效。

### Entailment Map
1. **Clause**: 在 tool_crash 场景中，BT Runtime 捕获异常并恢复 tick 前内存黑板快照且重置树，5/5 无脏状态通过（scratch=None），而仅把异常作为观察继续循环的纯 ReAct 5/5 残留 scratch=dirty；该回滚仅覆盖内存态，不含磁盘/HTTP 等外部副作用。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L125-L130`
   - **Verbatim Quote**: "`tool_crash` 中 `compute` 首次写入 `scratch=dirty` 与 `draft=corrupted` 后抛异常：  - BT：`Runtime` 捕获异常，恢复 tick 开始前的黑板快照并重置树；下一次 tick 重跑流水线，最终 `scratch=None`，5/5 通过，记录 1 次 rollback。 - ReAct：异常作为观察继续循环；它重试 `compute` 后得到正确 `draft`，但无法清除首次崩溃留下的 `scratch=dirty`，因此按“干净工作区交付”验收失败（5/5 脏状态）。  校准边界：这证明了 BT 的**内存黑板/树状态回滚**有效；不证明它能撤销文件写入、HTTP 请求等外部副作用。`demos/demo_html_game.py` 里写磁盘的 `ARTIFACT.write_text` 就不在 `Runtime` 快照范围内，真实系统需要幂等键或补偿动作。"
2. **Clause**: agent-bt-loop-demo 将 Blackboard 状态与 BT 执行节点及 Runtime 快照回滚解耦，在数学辅导工具崩溃时通过黑板快照加树索引 reset 回滚恢复。
   - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L18`
   - **Verbatim Quote**: "- 核心文件：`bt_agent/bt_core.py`（Status / Blackboard / Sequence / Selector / Retry / Inverter / RepeatForever / Runtime 快照回滚 / hot_swap / last_known_good）；`bt_agent/agent.py`（compile_tree 白名单校验、AgentLoop、pending replan 热替换）。 - 场景 A 数学辅导（`demos/demo_math_tutor.py`）：查公式工具瞬时失败 2 次被 Retry 接住 → 计算后端崩溃触发 tick_exception → 黑板快照 + 树索引 reset 回滚 → 异步计算 Running 跨 tick → 验算 → 作答 20%；LLM 只调用 1 次。"
3. **Clause**: 异常回滚必须同时恢复黑板快照并 reset root 与 last_known_good 树索引，否则 Sequence._idx 停留在崩溃子节点会跳过已回滚步骤。
   - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L22-L22`
   - **Verbatim Quote**: "- 一项重要踩坑（已写入 agent-sink）：异常回滚只恢复黑板不 reset 树索引 → Sequence._idx 仍停在崩溃子节点，下一 tick 会跳过已回滚步骤；修复为同时 reset root 与 last_known_good。"
4. **Clause**: 传统游戏 AI（Unreal AI Perception Component + Blackboard + Behavior Tree/EQS）提供了感知、共享键值黑板与决策树解耦的架构原型（引擎文档与概念摘要级）。
   - **Span**: `raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L51`
   - **Verbatim Quote**: "- F1. Unreal AI Perception Component：视觉/听觉等配置接入 Behavior Tree 快速入门（见 B3）；Blackboard 作为共享键值状态在 BT 节点间传递数据。（官方文档摘要级） - F2. 游戏 AI 黑板的经典架构来源：经典 Blackboard 架构（Hayes-Roth 1985）与游戏 AI 的共享黑板：Blackboard 让 Behavior Tree 与 Behavior Tree Service 共享世界状态，但不把规则写死在节点间调用里。（概念级，搜索关联） - F3. Environment Query System（EQS）以 Score 选择最优位置/对象，送入 Blackboard Key（见 B4）。"
5. **Clause**: 单次纯问答、单次翻译/事实问答/分类及创意聊天等无状态或开放生成任务不适合引入外置黑板与 BT 骨架。
   - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28`
   - **Verbatim Quote**: "- 混合：数学辅导 personal agent（多工具+验算+可打断时有增益；单次纯问答不适合）、开放研究（BT 只做外层护栏）。 - 不适合：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程。"

## 2. Seat 2 — Prosecutor 5-Vector Audit & Indictments

### 5-Vector Audit
- **`V1_CITATION_ENTAILMENT`**: Original card fails V1 fatally across all 3 citations: (1) 2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16 only defines BTStatus, BTNode.tick(), Sequence, and Selector in a game CombatAI video with zero mention of Perception, Blackboard, or Agents; (2) session.md#L17-L22 is a standalone BT+Blackboard demo record with zero Perception layer and zero flat-messages control arm; (3) traditional-game-ai-sources.md#L49-L52 summarizes UE5 game-NPC docs rather than LLM Agent experiments. Counsel's re-anchored spans are textually accurate.
- **`V2_OMITTED_COUNTEREVIDENCE`**: Original card omits 2026-12-20-react-vs-bt-benchmarks.md#L125-L130 and #L84-L97, which reveal that: (1) Blackboard snapshot rollback only restores in-memory keys (scratch=None) and explicitly fails to revert external side effects such as disk writes (ARTIFACT.write_text in demo_html_game.py), HTTP calls, or DB state; (2) uncheckpointed ReAct already passes 5/5 in 6 of 7 scenarios (5 of 6 non-budget scenarios); and (3) no real LLM messages dialogue history was ever tested.
- **`V3_SCOPE_SUBJECT_INFLATION`**: Original card asserts a universal 3-layer Agent rule ('分离感知、黑板与规划执行三层') despite zero implementation or testing of the Perception layer ('带来源与时效的事实归一化') anywhere in raw/. Counsel silently amputates the Perception layer to salvage a 2-component conditional claim ('内存黑板与 BT 执行解耦并同步快照回滚'), yet still omits from proposed_claim that verification used only a deterministic Mock LLM against a snapshot-free baseline rather than real LLM messages or a simple JSON state checkpoint.
- **`V4_FORECAST_AS_FACT`**: Clean: neither original card nor Counsel presents future year/hardware/model forecasts as empirical facts.
- **`V5_CIRCULAR_FALSIFIER`**: Clean: both original and Counsel falsifiers specify empirically testable ablations comparing externalized Blackboard state against flat messages history or single-layer state on dirty-state recovery and auditability; no unsplit negated anti-pattern applies.

### Indictments
- **`IND-01` [`fatal` · `V1_CITATION_ENTAILMENT`]**: Original card claim ('Agent 应像游戏 AI 一样分离感知、黑板与规划执行三层') anchored to raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16
  - **Span**: `raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16`
  - **Verbatim Quote**: "- 00:00-00:21 先定义 BTStatus 枚举：Success / Failure / Running。Success 与 Failure 是逻辑终点；Running 允许异步动作跨多个 Tick 执行而不中断逻辑。 - 00:21-00:33 所有节点继承抽象基类 BTNode，只定义抽象 tick()；逻辑判断和动作执行都封装在各节点的 Tick 里，Tick 是驱动整棵树运转的唯一动力源。 - 00:33-00:49 Sequence 顺序器实现逻辑与：按顺序执行子节点，当前节点成功才继续，一旦失败立即中断。 - 00:49-00:59 Selector 选择器对应逻辑或：只要有一个子节点返回成功或运行中，就停止遍历并向上反馈，适合有优先级的可选行为。"
  - **Defect Proof**: Cross-wired citation: lines 13-16 of the video notes exclusively describe BTStatus, BTNode.tick() (where condition checks and actions are encapsulated directly inside tick()), Sequence, and Selector, without a single word about Perception layers, Blackboards, or LLM Agent state.
  - **Counterexample / Missing Test**: Purge 2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16 from evidence_sources.
- **`IND-02` [`fatal` · `V1_CITATION_ENTAILMENT`]**: Original card Chain of Reasoning citing raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22 to prove 3-layer Perception-Blackboard-Planning superiority over flat dialogue messages
  - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22`
  - **Verbatim Quote**: "- 核心文件：`bt_agent/bt_core.py`（Status / Blackboard / Sequence / Selector / Retry / Inverter / RepeatForever / Runtime 快照回滚 / hot_swap / last_known_good）；`bt_agent/agent.py`（compile_tree 白名单校验、AgentLoop、pending replan 热替换）。 - 场景 A 数学辅导（`demos/demo_math_tutor.py`）：查公式工具瞬时失败 2 次被 Retry 接住 → 计算后端崩溃触发 tick_exception → 黑板快照 + 树索引 reset 回滚 → 异步计算 Running 跨 tick → 验算 → 作答 20%；LLM 只调用 1 次。 - 场景 B single HTML 小游戏（`demos/demo_html_game.py`）：写文件工具第一次 file lock 失败重试 → v1 测试报 missing(score, restart) → 触发 replan → LLM 生成 v2 计划热替换 → patch → 测试 Running→PASS → 交付真实产物 `demos/out/snake.html`；LLM 调用 2 次、replans=1。 - 场景 C 中断与回滚（`demos/demo_interrupt_rollback.py`）：Selector 每 tick 从 0 重评估，第 3 tick 高优先级 interrupt 分支抢占正在 Running 的长任务并清 scratch；坏计划 hot_swap 后工具崩溃 → 自动回滚 last_known_good 旧树 + 黑板恢复，下一 tick 旧树正常完成。 - 验收：`tests/test_demo.py` → TOTAL 32 checks PASSED；`run_demo.py` 生成 `out/trace-report.html`（Playwright 校验 0 console error）。 - 一项重要踩坑（已写入 agent-sink）：异常回滚只恢复黑板不 reset 树索引 → Sequence._idx 仍停在崩溃子节点，下一 tick 会跳过已回滚步骤；修复为同时 reset root 与 last_known_good。"
  - **Defect Proof**: session.md#L17-L22 is merely a standalone BT demo record: (1) bt_core.py and agent.py do NOT implement any separate Perception layer ('归一化为带来源与时效的事实'); (2) it executes zero baseline comparison against flat messages history. The remaining original citation (traditional-game-ai-sources.md#L49-L52) is merely an Unreal Engine 5 game-NPC documentation summary.
  - **Counterexample / Missing Test**: Implement a provenance/TTL Perception layer and run a controlled comparison against flat messages history and single-layer JSON state.
- **`IND-03` [`fatal` · `V2_OMITTED_COUNTEREVIDENCE`]**: Original card Falsification Boundary ('只要有跨 tick 异步、失败恢复、多工具或审计需求，分层就有明显收益') and uncalibrated rollback scope
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L125-L130`
  - **Verbatim Quote**: "`tool_crash` 中 `compute` 首次写入 `scratch=dirty` 与 `draft=corrupted` 后抛异常：  - BT：`Runtime` 捕获异常，恢复 tick 开始前的黑板快照并重置树；下一次 tick 重跑流水线，最终 `scratch=None`，5/5 通过，记录 1 次 rollback。 - ReAct：异常作为观察继续循环；它重试 `compute` 后得到正确 `draft`，但无法清除首次崩溃留下的 `scratch=dirty`，因此按“干净工作区交付”验收失败（5/5 脏状态）。  校准边界：这证明了 BT 的**内存黑板/树状态回滚**有效；不证明它能撤销文件写入、HTTP 请求等外部副作用。`demos/demo_html_game.py` 里写磁盘的 `ARTIFACT.write_text` 就不在 `Runtime` 快照范围内，真实系统需要幂等键或补偿动作。"
  - **Defect Proof**: Omits two critical counterfacts from the controlled benchmark: (1) Runtime Blackboard rollback only covers in-memory dictionary keys and explicitly fails to roll back filesystem writes (ARTIFACT.write_text), HTTP requests, or database mutations; (2) across transient failure, test-failure replanning, user interrupt, and persistent failure (#L84-L97), the baseline without Blackboard rollback already achieved 5/5 (100%) task recovery.
  - **Counterexample / Missing Test**: Evaluate tool crashes with external disk/API side effects and compare Blackboard+BT against a plain ReAct loop with a single JSON state checkpoint.
- **`IND-04` [`fatal` · `V3_SCOPE_SUBJECT_INFLATION`]**: Original 3-layer architectural claim ('Agent 应像游戏 AI 一样分离感知、黑板与规划执行三层') and Counsel's proposed_claim ('在需故障恢复的多工具流程中，借鉴游戏 AI 将结构化内存黑板与 BT 执行解耦并同步快照回滚，可消除工具崩溃残留的内存脏状态')
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L5-L5`
  - **Verbatim Quote**: "证据级别：**本地实测（确定性 Mock LLM）**。本实验验证的是执行骨架差异，不是真实 LLM 的语义推理能力，也不是线上 token 账单。"
  - **Defect Proof**: First, the 3-layer thesis (specifically the Perception normalization layer) has zero empirical evidence in raw/ (requiring downgrade/carve-out). Second, even Counsel's narrowed 2-component Blackboard+BT conditional claim omits from proposed_claim that bench.py runs on a deterministic Mock LLM (never testing real LLM natural-language messages context pollution) and only beats a baseline deliberately stripped of state checkpoints (#L28, #L175), leaving 'Blackboard+BT separation vs single JSON state dict checkpoint' unseparated.
  - **Counterexample / Missing Test**: 4-arm real-LLM ablation: (A) flat messages history, (B) ReAct + single JSON state dict checkpoint, (C) 2-layer Blackboard + BT Runtime, (D) 3-layer Perception (provenance/TTL) + Blackboard + BT.

## 3. Seat 1b — Bounded Counsel Rebuttal

- *(No rebuttal round executed)*

## 4. Seat 3 — Epistemic Judge Ruling

- **Final Adjudicated Claim**: 确定性 Mock 多工具故障恢复任务中，外置内存黑板与执行树同步快照回滚可消除崩溃内存脏状态（独立感知层待实证）
- **Verdict**: `conditional` (confidence: `high-inference`)
- **Scope Boundary**: 仅适用于含多步工具调用、跨 tick 异步推进与故障崩溃回滚（干净工作态验收）需求的任务流程，实测支撑限于确定性 Mock LLM 受控基准的 tool_crash 场景（BT Runtime 恢复 tick 前内存黑板快照并同步重置执行树索引，以 5/5 达成 scratch=None 无脏状态通过，而无快照纯 ReAct 仅把异常当作观察继续循环导致 5/5 残留 scratch=dirty）。严格排除与边界：(1) 显式排除单步无状态短问答、单次翻译/事实分类与短陪伴对话——此类场景无跨步状态恢复需求，外置结构化黑板与执行树协议只会增加额外 schema 同步与初始计划编译开销；(2) Runtime 黑板回滚仅覆盖进程内内存键值状态，无法撤销磁盘写入（如 ARTIFACT.write_text）、网络请求或数据库变更等外部 I/O 副作用（须另配幂等键或补偿动作）；(3) 原卡主张的独立“感知层（带来源与时效 TTL 的事实归一化）”仅具 Unreal Engine AIPerception+Blackboard+EQS 文档摘要级概念类比，在 raw/ 中无任何 Agent 侧代码实现或消融实验；(4) 尚未在真实长上下文 LLM messages 对话历史或带单层 JSON state checkpoint 的现代 ReAct 基线下做对照实测。
- **Surviving Fatal Indictments**: IND-01, IND-02, IND-03, IND-04
- **Verified Evidence Spans**: raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L88-L89, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L125-L130, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L175, raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28
- **Stricken False-Entailment Spans**: raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16, raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22

### Judicial Rationale

依据司法四律裁定：(1) 按第一律严格剔除两条不蕴含/错配引用——raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16（IND-01：仅定义游戏节点 tick/Sequence/Selector，只字未提感知层、黑板或 Agent 状态）与 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22（IND-02：仅为单臂 BT+Blackboard 演示记录，既未实现带来源/时效归一化的独立感知层，也无任何对比扁平 messages 历史的对照实验），同时保留 UE 感知/黑板/EQS 基础架构文献来源（traditional-game-ai-sources.md#L49-L52）并锚定至受控基准 tool_crash 实测与任务边界证据（benchmarks.md#L88-L89、#L125-L130、#L170-L175，session.md#L27-L28）；(2) 按第二律，四项致命指控（IND-01~IND-04）均存活，禁止裁定 verified；将原卡未经证实的三层普适断言收缩为 conditional（high-inference），在标题主张中如实剥离尚未实证的独立感知层并限定于确定性 Mock 多工具故障恢复的内存态黑板+执行树同步快照回滚，且在 scope_boundary 中显式区分多步异步/崩溃回滚适用任务与单步无状态短问答排除边界及外部 I/O 不回滚局限。
