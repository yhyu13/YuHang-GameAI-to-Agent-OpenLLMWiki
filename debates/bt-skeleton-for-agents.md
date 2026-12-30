---
type: debate_receipt
target_card: "conclusion/bt-skeleton-for-agents"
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

# Pro-Forum Debate Receipt — `conclusion/bt-skeleton-for-agents`

- **Verdict Status**: `conditional` (`epistemic_zone: truth_core`, `assertable: true`)
- **Seat 1 (Counsel)**: `35bf55dc-81a7-4910-82e2-741a067726e0` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#counsel--35bf55dc-81a7-4910-82e2-741a067726e0.transcript.jsonl`
- **Seat 2 (Prosecutor)**: `90f2d452-0a47-4844-a77a-9590f4e677e3` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#prosecutor--90f2d452-0a47-4844-a77a-9590f4e677e3.transcript.jsonl`
- **Seat 3 (Epistemic Judge)**: `b0a67438-09f8-4bc4-acfb-3d0eb69f090c` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#judge--b0a67438-09f8-4bc4-acfb-3d0eb69f090c.transcript.jsonl`

## 1. Seat 1 — Counsel Brief & Entailment Map

- **Proposed Claim**: 在步骤可枚举的多工具故障与预算约束流程中，以 BT 作执行骨架且仅在规划或重规划时调 LLM，较无快照纯 ReAct 降低调用并提升内存态恢复
- **Epistemic Kind**: `conditional_rule` (recommended: `conditional`)
- **Proposed Scope Boundary**: 仅在确定性 Mock LLM 受控基准（固定种子 20261220，7 个多工具场景×5 次重复=70 次运行）及本地 agent-bt-loop-demo（32 项断言）中成立：适用于步骤可枚举、需树内 Retry(3)、进程内 Blackboard 快照回滚、Selector 每 tick 无 LLM 中断重评估或严格调用预算（如 llm_call_budget=6）的多工具流程。严格排除与边界：(1) 未测真实 LLM 语义规划质量、JSON 幻觉或真实 tokenizer/API 计费；(2) Runtime 回滚仅覆盖内存态黑板与树索引，不自动撤销磁盘写入、HTTP 或数据库等外部副作用；(3) 基线为不内置快照/Retry/取消令牌的纯 ReAct，且在 happy_path、瞬时失败、测试失败重规划、用户中断与持续失败 5 个场景中纯 ReAct 同样 5/5 通过；(4) 排除单步无状态问答/翻译/分类（Token proxy 下 BT 初始计划 520 高于 ReAct 单步 240）、创意写作/陪伴聊天及纯固定 DAG。
- **Falsification Condition**: 在共享相同工具集、故障注入与调用预算的多工具真实 LLM 对照实验中，若每步调用模型或仅带轻量重试/检查点的标准 ReAct 循环在工具崩溃后的干净状态验收率、真实 API token 账单与中断处理上均不劣于（或优于）BT 骨架方案，则此条件性结论失效。

### Entailment Map
1. **Clause**: 在 70 次固定种子多工具受控基准中，BT 骨架通过率 35/35（100%）高于纯 ReAct 的 25/35（71.4%，差异在工具崩溃干净状态验收与调用预算耗尽），总 LLM 调用从 175 次降至 40 次（减少 77.1%）。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L16-L18`
   - **Verbatim Quote**: "- 固定种子 `20261220`，7 个多工具场景 × 2 个引擎 × 每格重复 5 次，共 **70 次运行**。两引擎使用同一套工具实现、同一故障注入、同一验收函数、同一 `max_ticks` 与 `llm_call_budget` 约束。 - **任务通过**：BT 骨架 `35/35`（100%）；纯 ReAct `25/35`（71.4%）。差异集中在两个场景：工具崩溃后的干净状态验收（ReAct `0/5`，BT `5/5`）与 LLM 调用预算耗尽（ReAct `0/5`，BT `5/5`）。其余 5 个场景两者都通过。 - **LLM 调用成本**：BT 平均 `1.14` 次/场景运行，ReAct 平均 `5.00` 次；35 次运行总调用 BT `40` 次，ReAct `175` 次（减少 77.1%）。"
2. **Clause**: BT 骨架仅在初始计划与热替换重规划时调用 LLM，瞬时失败重试、异常黑板快照回滚及用户中断抢占分别由树内 Retry(3)、Runtime 与 Selector 确定性执行。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L32-L33`
   - **Verbatim Quote**: "   - 直接复用 `projects/agent-bt-loop-demo/bt_agent/` 的 `AgentLoop`、`compile_tree` 和 `Runtime`。    - LLM 只在初始计划与热替换重规划时调用；工具失败由树内 `Retry(3)` 处理；异常由 `Runtime` 回滚黑板快照并重置树；`Selector` 每 tick 从头重评估，用于用户中断抢占；测试失败通过 `pending_replan` 触发重规划热替换。"
3. **Clause**: 本地 agent-bt-loop-demo 实现 Status/Blackboard/Sequence/Selector/Retry/Runtime 快照回滚与热替换白名单校验，在三类场景通过 32 项测试断言。
   - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L21`
   - **Verbatim Quote**: "- 核心文件：`bt_agent/bt_core.py`（Status / Blackboard / Sequence / Selector / Retry / Inverter / RepeatForever / Runtime 快照回滚 / hot_swap / last_known_good）；`bt_agent/agent.py`（compile_tree 白名单校验、AgentLoop、pending replan 热替换）。 - 场景 A 数学辅导（`demos/demo_math_tutor.py`）：查公式工具瞬时失败 2 次被 Retry 接住 → 计算后端崩溃触发 tick_exception → 黑板快照 + 树索引 reset 回滚 → 异步计算 Running 跨 tick → 验算 → 作答 20%；LLM 只调用 1 次。 - 场景 B single HTML 小游戏（`demos/demo_html_game.py`）：写文件工具第一次 file lock 失败重试 → v1 测试报 missing(score, restart) → 触发 replan → LLM 生成 v2 计划热替换 → patch → 测试 Running→PASS → 交付真实产物 `demos/out/snake.html`；LLM 调用 2 次、replans=1。 - 场景 C 中断与回滚（`demos/demo_interrupt_rollback.py`）：Selector 每 tick 从 0 重评估，第 3 tick 高优先级 interrupt 分支抢占正在 Running 的长任务并清 scratch；坏计划 hot_swap 后工具崩溃 → 自动回滚 last_known_good 旧树 + 黑板恢复，下一 tick 旧树正常完成。 - 验收：`tests/test_demo.py` → TOTAL 32 checks PASSED；`run_demo.py` 生成 `out/trace-report.html`（Playwright 校验 0 console error）。"
4. **Clause**: 基准校准将 BT 骨架限定为步骤可枚举且需恢复/抢占/成本控制的条件性结论，并指出单步简单任务下 BT 初始计划估算开销（520）大于纯 ReAct 单步（240）。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166`
   - **Verbatim Quote**: "| “BT 骨架适合固定多工具流程” | **支持条件性结论** | 保留“步骤可枚举、需恢复/抢占/成本控制”的适用范围；单步简单任务下 BT 初始计划 520 大于 ReAct 单步 240（公式推断，非实测项） |"
5. **Clause**: 实测结论受限于确定性 Mock LLM、Token 公式估算、仅内存态回滚（不含外部 I/O 副作用）及不带快照/取消令牌的特定纯 ReAct 基线。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L175`
   - **Verbatim Quote**: "1. **Mock 不是真 LLM**：场景策略与故障处理都由确定性 Mock LLM 编码，未测真实模型的规划质量、幻觉、JSON 失败、工具参数错误或提示词敏感性。两引擎共享同一任务知识，因此结论只反映执行骨架成本与恢复机制。 2. **Token 为估算**：所有 token 数值来自上文公式，不是真实 tokenizer、上下文缓存或供应商账单；真实比例会随 prompt 结构、历史压缩、模型和缓存策略变化。 3. **仅内存状态**：`Runtime` 回滚黑板快照和树状态，不覆盖文件系统、网络、数据库等外部副作用；工具崩溃场景的“干净验收”是内存契约。 4. **重复次数只验证确定性**：同一种子重复 5 次证明实现可复现，不提供跨种子/温度的统计方差。真实 LLM 需要多模型、多温度、多任务样本重复实验。 5. **Tick 口径不同**：BT 一个 tick 可连续执行多个同步节点，ReAct 一步固定是一次 LLM + 一次工具；tick 数不能等同于墙钟延迟或工具调用次数。 6. **基线边界特定**：纯 ReAct 基线按需求不内置快照、Retry、抢占；若换成带 checkpoint/取消令牌的 ReAct 框架，结果会更接近 BT。反过来，本基线已经能观察失败和中断并改选动作，不是刻意削弱。"
6. **Clause**: 单次纯问答、单次翻译/分类、创意写作/陪伴聊天及纯 DAG 固定流程不适合套用 BT 骨架，开放研究仅适合以 BT 作外层护栏。
   - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28`
   - **Verbatim Quote**: "- 混合：数学辅导 personal agent（多工具+验算+可打断时有增益；单次纯问答不适合）、开放研究（BT 只做外层护栏）。 - 不适合：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程。"

## 2. Seat 2 — Prosecutor 5-Vector Audit & Indictments

### 5-Vector Audit
- **`V1_CITATION_ENTAILMENT`**: Original card fails V1 fatally: 2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L20 is a 156.5s JS game CombatAI tutorial whose own file (#L26) warns it contains zero LLM content; traditional-game-ai-sources.md#L16-L21 comprises search snippets on UE5/ROS/3D game characters; and session.md#L17-L22 is a single-arm demo without a ReAct baseline. Counsel re-anchors to 2026-12-20-react-vs-bt-benchmarks.md with valid quotes.
- **`V2_OMITTED_COUNTEREVIDENCE`**: Original card omits 2026-12-20-react-vs-bt-benchmarks.md, hiding that: (1) pure ReAct passes 5/5 in 5 of 7 multi-tool scenarios (including transient failure, test-failure replan, user interrupt in equal 3 ticks, and persistent failure); (2) BT tick count does not prove lower wall-clock latency (and takes 12 vs 6 ticks in long_loop_budget); (3) rollback covers only in-memory state, not disk/HTTP side effects; and (4) single-step simple tasks suffer upfront token-proxy overhead (BT 520 > ReAct 240).
- **`V3_SCOPE_SUBJECT_INFLATION`**: Original card inflates a fixed-seed deterministic Mock-LLM harness test into an unconditional rule ('不要在每一个 tick 调用 LLM'). Counsel properly downgrades to conditional, but Counsel's headline proposed_claim still leaks scope by stating '仅在规划或重规划时调 LLM' without explicitly qualifying in the headline claim that only a deterministic Mock LLM (never real LLM JSON compilation/hallucination or real API token caching) and a parameter-specific budget (llm_call_budget=6) were tested.
- **`V4_FORECAST_AS_FACT`**: Clean: neither original card nor Counsel asserts unshipped future year/hardware/model forecasts.
- **`V5_CIRCULAR_FALSIFIER`**: Clean: both original and Counsel falsification conditions specify empirically testable multi-tool ReAct vs BT comparisons on reliability, recovery, and cost, and this card does not center on an unsplit negated anti-pattern.

### Indictments
- **`IND-01` [`fatal` · `V1_CITATION_ENTAILMENT`]**: Original card claim ('行为树宜作 Agent 的确定性执行骨架，LLM 只在规划或重规划时介入') anchored to raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L20
  - **Span**: `raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L25-L27`
  - **Verbatim Quote**: "- 我们据原片做成了 behavior-tree-llm-BV18BFKzDETh 项目：tier0 skill game-ai-behavior-tree-llm、14 页 PPT、244 秒 Edge-TTS 口播片、AI 小镇×宝可梦馆主 single HTML demo、spec workbench、评审记录与验收。 - 原片只讲最小行为树内核，不包含任何 LLM/Jev 内容；后者是项目延伸设计与外部调研，不能误记成原片观点。 - 最小树形：RepeatForever(Sequence(Selector(Inverter(IsLowHealth), FindPlayer), AttackPlayer))，每秒 tick 一次。"
  - **Defect Proof**: Original citation #L13-L20 describes a pure game CombatAI loop driven by setInterval, and line 26 of the same file explicitly forbids attributing LLM/Agent claims to the video. Neither the video notes, the UE5/ROS/3D-game search snippets (traditional-game-ai-sources.md#L16-L21), nor the single-arm demo log (session.md#L17-L22) contains a ReAct control experiment.
  - **Counterexample / Missing Test**: Purge non-entailing video/game-doc citations for the comparative claim and anchor strictly to controlled benchmark evidence.
- **`IND-02` [`fatal` · `V2_OMITTED_COUNTEREVIDENCE`]**: Original card Chain of Reasoning ('LLM 输出自由计划每步重新推理会带来延迟/成本/脏状态不可恢复；BT 的 Running/Selector 重评估/Retry/last_known_good 天然覆盖这些故障面')
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L17-L20`
  - **Verbatim Quote**: "- **任务通过**：BT 骨架 `35/35`（100%）；纯 ReAct `25/35`（71.4%）。差异集中在两个场景：工具崩溃后的干净状态验收（ReAct `0/5`，BT `5/5`）与 LLM 调用预算耗尽（ReAct `0/5`，BT `5/5`）。其余 5 个场景两者都通过。 - **LLM 调用成本**：BT 平均 `1.14` 次/场景运行，ReAct 平均 `5.00` 次；35 次运行总调用 BT `40` 次，ReAct `175` 次（减少 77.1%）。 - **Token proxy**：在下方显式假设下，BT 平均 `614.3` /场景运行，ReAct 平均 `1842.9`；35 次运行总估算 BT `21500`，ReAct `64500`（减少 66.7%）。这不是实测 tokenizer 或 API 计费。 - **不能说的事**：本实验没有证明 BT 在真实 LLM 语义推理上更强；也没有证明 BT tick 更接近墙钟延迟。成功路径两者同样通过；用户中断场景两者 tick 数相同（均为 3），BT 的优势是少调用 LLM，而不是让 ReAct 无法响应中断。"
  - **Defect Proof**: Omits controlled counterevidence showing that pure ReAct passes 5/5 in 5 of 7 scenarios (transient failure, test-failure replan, user interrupt in 3 ticks, persistent failure, happy path), that BT tick count is NOT proof of lower wall-clock latency, that Runtime rollback fails to revert disk/network side effects (#L130), and that single-step tasks invert upfront token-proxy cost (BT 520 vs ReAct 240, #L166).
  - **Counterexample / Missing Test**: Measure real wall-clock latency, external I/O compensation rollback, and single-step vs multi-step cost crossover under real API billing.
- **`IND-03` [`fatal` · `V3_SCOPE_SUBJECT_INFLATION`]**: Original universal claim ('行为树宜作 Agent 的确定性执行骨架，LLM 只在规划或重规划时介入') and Counsel's proposed_claim ('...以 BT 作执行骨架且仅在规划或重规划时调 LLM...') omitting the deterministic Mock-LLM subject bound from the headline claim
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L176`
  - **Verbatim Quote**: "1. **Mock 不是真 LLM**：场景策略与故障处理都由确定性 Mock LLM 编码，未测真实模型的规划质量、幻觉、JSON 失败、工具参数错误或提示词敏感性。两引擎共享同一任务知识，因此结论只反映执行骨架成本与恢复机制。 2. **Token 为估算**：所有 token 数值来自上文公式，不是真实 tokenizer、上下文缓存或供应商账单；真实比例会随 prompt 结构、历史压缩、模型和缓存策略变化。 3. **仅内存状态**：`Runtime` 回滚黑板快照和树状态，不覆盖文件系统、网络、数据库等外部副作用；工具崩溃场景的“干净验收”是内存契约。 4. **重复次数只验证确定性**：同一种子重复 5 次证明实现可复现，不提供跨种子/温度的统计方差。真实 LLM 需要多模型、多温度、多任务样本重复实验。 5. **Tick 口径不同**：BT 一个 tick 可连续执行多个同步节点，ReAct 一步固定是一次 LLM + 一次工具；tick 数不能等同于墙钟延迟或工具调用次数。 6. **基线边界特定**：纯 ReAct 基线按需求不内置快照、Retry、抢占；若换成带 checkpoint/取消令牌的 ReAct 框架，结果会更接近 BT。反过来，本基线已经能观察失败和中断并改选动作，不是刻意削弱。 7. **预算结论依赖参数**：`long_loop_budget` 的胜负由共享 `llm_call_budget=6` 决定，不能外推成“BT 适合所有长循环”。"
  - **Defect Proof**: The original card generalizes from a deterministic Mock-LLM harness to real LLM Agents (fatal against verified). Even Counsel's conditional proposed_claim omits '在确定性 Mock LLM 受控基准下' from the headline proposition: with a real LLM, upfront tree-DSL JSON generation errors, replan churn, prompt-prefix caching on ReAct turns, or checkpointed ReAct baselines remain completely untested, and long_loop_budget win rate depends specifically on llm_call_budget=6.
  - **Counterexample / Missing Test**: Multi-model, multi-temperature real-LLM benchmark measuring compile_tree JSON failure rates, cached API token bills, and parity against checkpointed ReAct.

## 3. Seat 1b — Bounded Counsel Rebuttal

- *(No rebuttal round executed)*

## 4. Seat 3 — Epistemic Judge Ruling

- **Final Adjudicated Claim**: 确定性 Mock 基准下，步骤可枚举多工具故障与预算受限流程以 BT 作执行骨架、仅规划或重规划调 LLM 优于无快照纯 ReAct
- **Verdict**: `conditional` (confidence: `high-inference`)
- **Scope Boundary**: 仅在步骤可枚举、含多步多工具协同、跨 tick 异步执行（Running）、瞬时失败重试（Retry(3)）、进程内故障快照回滚（Runtime 回滚）、用户中断优先级重评估（Selector 每 tick 无 LLM 检查）或严格调用预算（如 llm_call_budget=6）的任务结构中成立，实测锚定于确定性 Mock LLM 受控基准（固定种子 20261220，70 次运行：BT 通过率 35/35 vs 无快照纯 ReAct 25/35，总调用减少 77.1%）与本地 agent-bt-loop-demo（32 项断言）。严格排除与边界：(1) 排除单步无状态短问答、单次翻译与事实分类（Token proxy 公式下 BT 初始树 DSL 计划开销 520 高于单步 ReAct 的 240，引入外部 BT 编译徒增不必要开销），以及开放创意写作、陪伴聊天和纯静态固定 DAG；(2) 无快照纯 ReAct 在 happy_path、瞬时失败、测试失败重规划、用户中断（同为 3 tick）与持续失败 5 类场景中亦 5/5 通过，且 BT tick 数不等同于墙钟延迟（长循环中 BT 12 tick vs ReAct 6 tick）；(3) Runtime 回滚仅覆盖进程内内存态，不自动撤销文件写入、HTTP 或数据库等外部 I/O 副作用；(4) 尚未在真实 LLM（树 JSON 编译失败率、真实 API 前缀缓存计费）及带 checkpoint/取消令牌的现代 ReAct 基线下复测。
- **Surviving Fatal Indictments**: IND-01, IND-02, IND-03
- **Verified Evidence Spans**: raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L16-L20, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L32-L33, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L176, raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22, raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28, raw/documents/2026-12-19-traditional-game-ai-sources.md#L16-L21
- **Stricken False-Entailment Spans**: raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L20

### Judicial Rationale

依据司法四律裁定：(1) 按第一律剔除原卡错配引用 raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L20（IND-01：该视频仅讲纯游戏 CombatAI 定时器循环，同文件第 26 行明确警告“不包含任何 LLM/Jev 内容……不能误记成原片观点”），保留有效基础文献（traditional-game-ai-sources.md#L16-L21）与本地实现记录（session.md#L17-L22），并补入 70 次受控基准核心证据（benchmarks.md#L16-L20、#L32-L33、#L166、#L170-L176）；(2) 按第二律，IND-01、IND-02（原卡遗漏纯 ReAct 在 5/7 场景同样 100% 通过、tick 不等于墙钟延迟、回滚仅限内存态、单步开销倒挂 520>240 等反证）与 IND-03（原卡及辩护方标题主张未显式限定“确定性 Mock 基准”与“对比无快照纯 ReAct”）均成立，严格禁止裁定 verified；(3) 鉴于受控基准在步骤可枚举多工具崩溃回滚与调用预算受限场景下确有可复现的机制性收益，裁定降级为 conditional（high-inference），并在标题主张与适用边界中显式锁定 Mock 基准、多步异步恢复/回滚适用域及单步无状态短问答排除域。
