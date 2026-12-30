---
type: debate_receipt
target_card: "conclusion/agent-believability-under-constraints"
verdict_status: agnostic
epistemic_zone: auxiliary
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

# Pro-Forum Debate Receipt — `conclusion/agent-believability-under-constraints`

- **Verdict Status**: `agnostic` (`epistemic_zone: auxiliary`, `assertable: false`)
- **Seat 1 (Counsel)**: `35bf55dc-81a7-4910-82e2-741a067726e0` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#counsel--35bf55dc-81a7-4910-82e2-741a067726e0.transcript.jsonl`
- **Seat 2 (Prosecutor)**: `90f2d452-0a47-4844-a77a-9590f4e677e3` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#prosecutor--90f2d452-0a47-4844-a77a-9590f4e677e3.transcript.jsonl`
- **Seat 3 (Epistemic Judge)**: `b0a67438-09f8-4bc4-acfb-3d0eb69f090c` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#judge--b0a67438-09f8-4bc4-acfb-3d0eb69f090c.transcript.jsonl`

## 1. Seat 1 — Counsel Brief & Entailment Map

- **Proposed Claim**: 传统游戏 AI 向 Agent 可迁移的核心在于预算与可恢复约束下的行为工程范式（跨执行/选择/治理层），而非单一具体算法
- **Epistemic Kind**: `empirical` (recommended: `agnostic`)
- **Proposed Scope Boundary**: 当前 raw/ 仅包含两类局部证据：(1) 游戏 AI 综述 Zenodo 22177856 的未抓全文搜索摘要（提出游戏侧帧预算、可信度优先于最优性、设计师控制三约束及 FSM/BT/GOAP/Utility 四范式分工）；(2) 确定性 Mock LLM 下单一 BT 执行骨架对比无快照纯 ReAct 的 70 次受控运行。对于原卡“可迁移核心是跨层的可信行为工程范式而非具体算法”这一比较性母命题，raw/ 缺乏：(a) GOAP、Utility、EQS、AI Director 在 Agent 上的任何实测；(b) “迁移游戏 AI 工程范式 vs 迁移具体算法 vs 现代带状态 checkpoint/取消令牌的原生 Agent 编排框架”的受控消融实验；(c) 综述原文全文核验。故证据不足以裁定，归为 agnostic。
- **Falsification Condition**: 在真实 LLM 多工具基准中设置三组受控对照——(A) 带状态 checkpoint、重试与取消令牌的现代原生工具循环、(B) 游戏 AI 多层范式（BT+Utility+Director）、(C) 直接复用传统游戏 AI 算法库：若 (B) 相比 (A) 在可靠性与成本上无统计显著增益，或 (C) 不经约束改写即可在开放任务中稳定胜出，则该母命题被证伪。

### Entailment Map
1. **Clause**: Zenodo 22177856 搜索摘要将传统游戏 AI 概括为帧预算、可信度优先于最优性、设计师控制三约束下的 believability engineering 及 FSM/BT/GOAP/Utility 演化。
   - **Span**: `raw/documents/2026-12-19-traditional-game-ai-sources.md#L8-L9`
   - **Verbatim Quote**: "- A1. Opponents and Worlds: A Narrative Review of Game AI from Finite-State Machines to Behavior Trees and Utility Systems — Zenodo record 22177856。摘要称游戏 AI 是 "believability engineering"，在帧预算、可信度优先于最优性、设计师控制三条约束下演化；决策线从 FSM → Behavior Tree → GOAP → Utility，现代 agent 是四者混合。https://www.zenodo.org/records/22177856/files/paper.pdf?download=1 （搜索摘要级） - A2. 游戏 AI 三大约束：frame budgets、believability over optimality、designer control；技术家族：FSM（简单可调试）、BT（模块化/响应式重评估/可复用，Halo 2）、GOAP（F.E.A.R. 运行时组合计划）、Utility（连续评分/需求曲线）。同 A1。（搜索摘要级）"
2. **Clause**: 综述摘要指出传统游戏 AI 四种决策范式分别承担状态、反应式执行、战术组合与连续偏好分工。
   - **Span**: `raw/documents/2026-12-19-traditional-game-ai-sources.md#L30-L30`
   - **Verbatim Quote**: "- C6. 决策四范式分工（A1 结论）：FSM 管简单状态；BT 管模块化反应式执行；GOAP/规划器管运行时战术组合；Utility 管连续偏好/细微差别；现代 agent 是混合体。"
3. **Clause**: 上述文献来源均为搜索引擎结果摘要，未逐页抓取全文核验，不能单独支撑跨领域因果归因。
   - **Span**: `raw/documents/2026-12-19-traditional-game-ai-sources.md#L3-L3`
   - **Verbatim Quote**: "检索工具：Cindy Web Search（provider: deepseek 搜索结果摘要），未逐页抓取全文；每条的核验级别在行内标注。"
4. **Clause**: 本地受控基准仅实测了具体 BT 算法骨架在 Mock LLM 多工具约束下相对纯 ReAct 的收益（通过率 35/35 vs 25/35，调用减少 77.1%），未涵盖 GOAP/Utility/Director。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L16-L18`
   - **Verbatim Quote**: "- 固定种子 `20261220`，7 个多工具场景 × 2 个引擎 × 每格重复 5 次，共 **70 次运行**。两引擎使用同一套工具实现、同一故障注入、同一验收函数、同一 `max_ticks` 与 `llm_call_budget` 约束。 - **任务通过**：BT 骨架 `35/35`（100%）；纯 ReAct `25/35`（71.4%）。差异集中在两个场景：工具崩溃后的干净状态验收（ReAct `0/5`，BT `5/5`）与 LLM 调用预算耗尽（ReAct `0/5`，BT `5/5`）。其余 5 个场景两者都通过。 - **LLM 调用成本**：BT 平均 `1.14` 次/场景运行，ReAct 平均 `5.00` 次；35 次运行总调用 BT `40` 次，ReAct `175` 次（减少 77.1%）。"
5. **Clause**: 基准明确指出纯 ReAct 基线未内置快照、Retry 与取消令牌，若换成带 checkpoint/取消令牌的现代框架结果会更接近 BT，故无法排除现代通用编排替代解释。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L175-L175`
   - **Verbatim Quote**: "6. **基线边界特定**：纯 ReAct 基线按需求不内置快照、Retry、抢占；若换成带 checkpoint/取消令牌的 ReAct 框架，结果会更接近 BT。反过来，本基线已经能观察失败和中断并改选动作，不是刻意削弱。"

## 2. Seat 2 — Prosecutor 5-Vector Audit & Indictments

### 5-Vector Audit
- **`V1_CITATION_ENTAILMENT`**: Original card fails V1 fatally: session.md#L24-L28 only lists task-fit categories for one specific algorithm (BT skeleton) rather than entailing that a 4-layer believability engineering paradigm transfers over specific algorithms; traditional-game-ai-sources.md#L8-L10 and #L30-L30 are unverified web-search snippets describing game AI history rather than LLM Agent transfer experiments. Counsel's 5 entailment_map quotes are valid and accurately anchored to justify downgrade to agnostic.
- **`V2_OMITTED_COUNTEREVIDENCE`**: Original card omits raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md, which tests only a single specific BT skeleton under deterministic Mock LLM and explicitly concedes (#L175) that equipping a modern ReAct framework with native state checkpoints and cancellation tokens converges toward BT—leaving the card's own post-hoc narrative steel-man empirically unrefuted.
- **`V3_SCOPE_SUBJECT_INFLATION`**: Original card inflates secondary search summaries of game AI (#L3未逐页抓取全文) and a single Mock-LLM BT+Blackboard demo into a sweeping 4-layer Agent engineering thesis (covering Perception normalization, EQS, Utility scoring, and AI Director pacing governance, none of which are implemented or tested in raw/). Counsel properly concedes agnostic.
- **`V4_FORECAST_AS_FACT`**: Clean: neither the original card nor Counsel presents future year/hardware/model forecasts as empirical facts.
- **`V5_CIRCULAR_FALSIFIER`**: Original card's falsification_condition is asymmetrically self-immunizing: it only triggers if unmodified game-engine AI codebases succeed directly in open tasks, failing to falsify the claim if Game AI multi-layer paradigms yield zero gain over modern checkpointed ReAct frameworks. Counsel fixes this with a 3-arm controlled falsifier; no --refuted anti-pattern split is needed on this card.

### Indictments
- **`IND-01` [`fatal` · `V1_CITATION_ENTAILMENT`]**: Original card claim ('传统游戏 AI 可迁移的核心是约束下的可信行为工程，而非具体算法') anchored to raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28
  - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28`
  - **Verbatim Quote**: "## 3. 能力矩阵摘要（详见 reports/deep-research-game-ai-for-agents.md 与 projects/agent-bt-loop-demo/CAPABILITY_MATRIX.md）  - 最适合 BT 骨架：长任务研究/每日简报、代码/HTML 技术开发循环、浏览器自动化、客服/教务多轮流程、实时游戏 NPC。 - 混合：数学辅导 personal agent（多工具+验算+可打断时有增益；单次纯问答不适合）、开放研究（BT 只做外层护栏）。 - 不适合：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程。"
  - **Defect Proof**: The cited span exclusively classifies task suitability for one specific algorithm ('BT 骨架') and contains zero evaluation of EQS, Utility AI, GOAP, or AI Director, nor any comparison proving 'paradigm transfer' over 'specific algorithm transfer'. The remaining two original citations (traditional-game-ai-sources.md#L8-L10, #L30-L30) only summarize game AI taxonomy without Agent transfer evidence.
  - **Counterexample / Missing Test**: Controlled 3-arm Agent ablation comparing (1) single BT algorithm skeleton, (2) multi-layer Game AI paradigm (BT + Utility/EQS + AI Director), and (3) modern native Agent orchestration.
- **`IND-02` [`fatal` · `V2_OMITTED_COUNTEREVIDENCE`]**: Original card Chain of Reasoning attributing execution, recovery, and preemption gains specifically to transferring traditional Game AI's 4-layer believability engineering paradigm
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L175`
  - **Verbatim Quote**: "1. **Mock 不是真 LLM**：场景策略与故障处理都由确定性 Mock LLM 编码，未测真实模型的规划质量、幻觉、JSON 失败、工具参数错误或提示词敏感性。两引擎共享同一任务知识，因此结论只反映执行骨架成本与恢复机制。 2. **Token 为估算**：所有 token 数值来自上文公式，不是真实 tokenizer、上下文缓存或供应商账单；真实比例会随 prompt 结构、历史压缩、模型和缓存策略变化。 3. **仅内存状态**：`Runtime` 回滚黑板快照和树状态，不覆盖文件系统、网络、数据库等外部副作用；工具崩溃场景的“干净验收”是内存契约。 4. **重复次数只验证确定性**：同一种子重复 5 次证明实现可复现，不提供跨种子/温度的统计方差。真实 LLM 需要多模型、多温度、多任务样本重复实验。 5. **Tick 口径不同**：BT 一个 tick 可连续执行多个同步节点，ReAct 一步固定是一次 LLM + 一次工具；tick 数不能等同于墙钟延迟或工具调用次数。 6. **基线边界特定**：纯 ReAct 基线按需求不内置快照、Retry、抢占；若换成带 checkpoint/取消令牌的 ReAct 框架，结果会更接近 BT。反过来，本基线已经能观察失败和中断并改选动作，不是刻意削弱。"
  - **Defect Proof**: The original card omits the repository's sole controlled benchmark, which tests only a concrete BT skeleton under deterministic Mock LLM and explicitly notes (#L175) that a modern ReAct framework equipped with native state checkpoints and cancellation tokens would converge toward BT—leaving the alternative explanation (generic modern orchestration primitives rather than Game AI paradigm transfer) unexcluded.
  - **Counterexample / Missing Test**: Real-LLM benchmark comparing multi-layer Game AI architecture against a modern checkpoint + retry + cancellation-token ReAct framework.
- **`IND-03` [`fatal` · `V3_SCOPE_SUBJECT_INFLATION`]**: Original card Claim Statement ('传统游戏 AI 可迁移到 Agent 的不是某个具体算法，而是"帧预算/成本约束下的可信行为工程"这一整套方法：确定性执行、状态外置、感知归一、失败可恢复、节奏可治理。')
  - **Span**: `raw/documents/2026-12-19-traditional-game-ai-sources.md#L3-L3`
  - **Verbatim Quote**: "检索工具：Cindy Web Search（provider: deepseek 搜索结果摘要），未逐页抓取全文；每条的核验级别在行内标注。"
  - **Defect Proof**: Inflates unverified search-engine snippets ('未逐页抓取全文') and a single Mock-LLM BT+Blackboard demo into an assertable cross-layer empirical conclusion covering Perception normalization, EQS selection, Utility scoring, and AI Director pacing governance, none of which have a single line of Agent benchmark evidence in raw/. Status cannot exceed agnostic.
  - **Counterexample / Missing Test**: Full-text primary literature verification plus empirical Agent prototypes and ablations for Perception normalization, Utility routing, and AI Director pacing governance.
- **`IND-04` [`scope_leak` · `V5_CIRCULAR_FALSIFIER`]**: Original card falsification_condition ('若发现 Agent 工程可以直接套用传统游戏 AI 代码库（不改变其对实时、设计师控制与可解释性的假设）即可在开放任务中获得稳定收益，此结论需下调。')
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L175-L175`
  - **Verbatim Quote**: "6. **基线边界特定**：纯 ReAct 基线按需求不内置快照、Retry、抢占；若换成带 checkpoint/取消令牌的 ReAct 框架，结果会更接近 BT。反过来，本基线已经能观察失败和中断并改选动作，不是刻意削弱。"
  - **Defect Proof**: The original falsifier only tests against wholesale copy-pasting of unmodified game-engine codebases and provides no falsification condition if the proposed Game AI 'believability engineering paradigm' fails to outperform standard modern checkpointed Agent orchestration.
  - **Counterexample / Missing Test**: Require falsification whenever multi-layer Game AI engineering shows no statistically significant reliability or cost gain over native checkpoint/retry/cancellation-token Agent frameworks.

## 3. Seat 1b — Bounded Counsel Rebuttal

- *(No rebuttal round executed)*

## 4. Seat 3 — Epistemic Judge Ruling

- **Final Adjudicated Claim**: 传统游戏 AI 向 Agent 迁移的核心是跨层可信行为工程范式而非单一具体算法（待多范式对照实证）
- **Verdict**: `agnostic` (confidence: `hypothesis`)
- **Scope Boundary**: 当前 raw/ 证据仅包含两类局部材料：(1) 搜索引擎摘要级游戏 AI 文献清单（Zenodo 22177856 提出游戏侧帧预算、可信度优先于最优性、设计师控制三约束及 FSM/BT/GOAP/Utility 四范式分工，未逐页抓取全文核验）；(2) 确定性 Mock LLM 下单一 BT 执行骨架对比无快照纯 ReAct 的 70 次本地基准测试。上述材料既未在 Agent 上实现或实测感知归一化、EQS、Utility AI、GOAP 与 AI Director 节奏治理，也未排除“带状态 checkpoint、重试与取消令牌的现代通用 Agent 编排框架即可收敛至同等效果”（benchmarks.md#L175）这一替代解释，故该跨层比较性母命题缺乏受控实证支撑，暂归入 agnostic。
- **Surviving Fatal Indictments**: IND-01, IND-02, IND-03
- **Verified Evidence Spans**: raw/documents/2026-12-19-traditional-game-ai-sources.md#L3-L3, raw/documents/2026-12-19-traditional-game-ai-sources.md#L8-L10, raw/documents/2026-12-19-traditional-game-ai-sources.md#L30-L30, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L16-L18, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L175
- **Stricken False-Entailment Spans**: raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28
- **Agnostic Reason**: `insufficient_evidence`
- **Decisive Test**: 在多模型、多温度真实 LLM 多工具故障与中断基准上，开展“现代带 checkpoint/取消令牌原生 Agent 框架 vs 单一 BT 骨架 vs 多层游戏 AI 架构（BT+Utility/EQS+Director）”三臂受控消融实验，并核验 Zenodo 22177856 等一手综述全文。

### Judicial Rationale

依据司法四律裁定：(1) 按第一律剔除错配引用 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28（IND-01：该段仅列出单一具体算法“BT 骨架”的任务适用分类，不仅未评测 EQS/Utility/GOAP/Director，反而与原卡“而非具体算法”的比较断言相悖），同时保留传统游戏 AI 综述与四范式分工基础文献来源（traditional-game-ai-sources.md#L8-L10、#L30-L30）并补入受控基准边界证据；(2) 按第二律与第三律，检察官三项致命指控（IND-01 引用不蕴含、IND-02 遗漏 benchmarks.md#L170-L175 中关于现代带 checkpoint/取消令牌 ReAct 框架结果会接近 BT 的反证边界、IND-03 将未抓全文的搜索摘要与单一 Mock BT 实验膨胀为跨感知/选择/节奏/治理四层的已验证范式结论）全部成立，原命题真值依赖尚未执行的多范式与现代 checkpoint 框架对照消融实验，依法不得进入 Truth Core，裁定为 agnostic（insufficient_evidence）并绑定三臂决定性实验与可证伪条件。
