---
type: debate_receipt
target_card: "conclusion/selective-transfer-not-wholesale--refuted"
verdict_status: refuted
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
lineage_parent: "conclusion/selective-transfer-not-wholesale"
updated: 2026-12-29
---

# Pro-Forum Debate Receipt — `conclusion/selective-transfer-not-wholesale--refuted`

- **Verdict Status**: `refuted` (`epistemic_zone: auxiliary`, `assertable: false`)
- **Seat 1 (Counsel)**: `35bf55dc-81a7-4910-82e2-741a067726e0` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#counsel--35bf55dc-81a7-4910-82e2-741a067726e0.transcript.jsonl`
- **Seat 2 (Prosecutor)**: `90f2d452-0a47-4844-a77a-9590f4e677e3` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#prosecutor--90f2d452-0a47-4844-a77a-9590f4e677e3.transcript.jsonl`
- **Seat 3 (Epistemic Judge)**: `b0a67438-09f8-4bc4-acfb-3d0eb69f090c` (`gemini-4-carbon-high (pro)`) — Trace: `debates/traces/session-traces.zip#judge--b0a67438-09f8-4bc4-acfb-3d0eb69f090c.transcript.jsonl`
- **Split Lineage Note**: Split auxiliary (refuted) extracted during Pro-Forum adjudication of conclusion/selective-transfer-not-wholesale.

## 1. Seat 1 — Counsel Brief & Entailment Map

- **Proposed Claim**: 游戏 AI（尤指 BT 骨架）向 Agent 迁移须按任务结构选型：仅在步骤可枚举且需恢复或预算控制的多工具流程占优，单步问答与开放创作不宜强套
- **Epistemic Kind**: `conditional_rule` (recommended: `conditional`)
- **Proposed Scope Boundary**: 受控定量证据仅覆盖确定性 Mock LLM 下 BT 骨架对比无快照纯 ReAct 的 7 个多工具场景（70 次运行）：BT 仅在需内存态崩溃回滚（tool_crash 5/5 vs 0/5）与严格调用预算（long_loop_budget 5/5 vs 0/5，llm_call_budget=6）两类任务结构下取得通过率优势，其余 5 个场景纯 ReAct 亦 5/5 通过（BT 仅降低调用次数，且中断场景两者均为 3 tick）。严格排除与边界：(1) 单步简单任务的开销倒挂（BT 初始计划 520 > ReAct 单步 240）基于 Token proxy 公式推断而非真实 tokenizer/API 实测；(2) 创意写作、陪伴聊天、单次翻译/问答与纯固定 DAG 的排除项，以及 FSM/BT/GOAP/Utility 的跨范式选型分工，在 raw/ 中基于定性会话矩阵与文献摘要，尚未在真实多模型跨任务基准上做穷尽对照（原卡旧引用项目 A 交付记录无任务选型对比，已重锚定至受控基准）。
- **Falsification Condition**: 在同时涵盖单步简单问答、开放创意生成与多工具故障长流程的真实 LLM 基准测试中，若不按任务结构裁剪的单一全栈游戏 AI 混合骨架（或单一通用 ReAct 循环）在全任务集的成功率、真实 Token/延迟成本与工程维护开销上均不劣于按任务特征分流选型方案，则此条件性结论失效。

### Entailment Map
1. **Clause**: 70 次受控运行显示 BT 的任务通过率优势仅集中在工具崩溃干净状态验收（5/5 vs 0/5）与调用预算耗尽（5/5 vs 0/5）两类场景，其余 5 个场景两者均通过且中断响应同为 3 tick。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L17-L20`
   - **Verbatim Quote**: "- **任务通过**：BT 骨架 `35/35`（100%）；纯 ReAct `25/35`（71.4%）。差异集中在两个场景：工具崩溃后的干净状态验收（ReAct `0/5`，BT `5/5`）与 LLM 调用预算耗尽（ReAct `0/5`，BT `5/5`）。其余 5 个场景两者都通过。 - **LLM 调用成本**：BT 平均 `1.14` 次/场景运行，ReAct 平均 `5.00` 次；35 次运行总调用 BT `40` 次，ReAct `175` 次（减少 77.1%）。 - **Token proxy**：在下方显式假设下，BT 平均 `614.3` /场景运行，ReAct 平均 `1842.9`；35 次运行总估算 BT `21500`，ReAct `64500`（减少 66.7%）。这不是实测 tokenizer 或 API 计费。 - **不能说的事**：本实验没有证明 BT 在真实 LLM 语义推理上更强；也没有证明 BT tick 更接近墙钟延迟。成功路径两者同样通过；用户中断场景两者 tick 数相同（均为 3），BT 的优势是少调用 LLM，而不是让 ReAct 无法响应中断。"
2. **Clause**: 能力矩阵校准明确“BT 骨架适合固定多工具流程”为条件性结论：仅保留步骤可枚举且需恢复/抢占/成本控制的适用范围，单步简单任务下 BT 初始计划估算（520）高于 ReAct 单步（240）。
   - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166`
   - **Verbatim Quote**: "| “BT 骨架适合固定多工具流程” | **支持条件性结论** | 保留“步骤可枚举、需恢复/抢占/成本控制”的适用范围；单步简单任务下 BT 初始计划 520 大于 ReAct 单步 240（公式推断，非实测项） |"
3. **Clause**: 能力矩阵摘要按任务结构划分适用性：多工具长流程最适合 BT，数学辅导仅在多工具+验算+可打断时有增益（单次纯问答不适合）、开放研究仅作外层护栏，创意写作/单次问答/纯 DAG 不适合。
   - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L26-L28`
   - **Verbatim Quote**: "- 最适合 BT 骨架：长任务研究/每日简报、代码/HTML 技术开发循环、浏览器自动化、客服/教务多轮流程、实时游戏 NPC。 - 混合：数学辅导 personal agent（多工具+验算+可打断时有增益；单次纯问答不适合）、开放研究（BT 只做外层护栏）。 - 不适合：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程。"
4. **Clause**: 传统游戏 AI 内部亦按任务结构将 FSM、BT、GOAP 与 Utility 分工于简单状态、反应式执行、运行时战术组合与连续偏好，而非单一范式全盘套用。
   - **Span**: `raw/documents/2026-12-19-traditional-game-ai-sources.md#L30-L30`
   - **Verbatim Quote**: "- C6. 决策四范式分工（A1 结论）：FSM 管简单状态；BT 管模块化反应式执行；GOAP/规划器管运行时战术组合；Utility 管连续偏好/细微差别；现代 agent 是混合体。"

## 2. Seat 2 — Prosecutor 5-Vector Audit & Indictments

### 5-Vector Audit
- **`V1_CITATION_ENTAILMENT`**: Original card fails V1 fatally: session.md#L3-L11 merely logs Project A artifact deliverables (video transcript, skill score, PPT, Edge-TTS video, single HTML demo) without any task-selection comparison; the body's numeric scores ('9/10', '6/10', '1/10', 'GUI 插件') do not exist anywhere in session.md#L24-L28 or raw/; and traditional-game-ai-sources.md#L8-L10 describes game AI history ('现代 agent 是四者混合') rather than selective Agent routing. Counsel's re-anchored citations are textually valid.
- **`V2_OMITTED_COUNTEREVIDENCE`**: Original card omits 2026-12-20-react-vs-bt-benchmarks.md#L84-L97 and #L176, hiding that even within multi-tool workflows pure ReAct passes 5/5 (100%) in 5 of 7 scenarios (with long_loop_budget depending specifically on llm_call_budget=6), while creative writing, companion chat, translation, and pure DAG exclusions have zero controlled benchmark runs in bench.py.
- **`V3_SCOPE_SUBJECT_INFLATION`**: Original card claims a multi-paradigm selector across 'BT/FSM/Utility/GOAP' despite zero Agent implementation or testing of FSM, Utility AI, or GOAP in raw/. Counsel narrows focus toward BT skeleton as conditional, but still leaks scope in proposed_claim by omitting the deterministic Mock-LLM bound, the uncheckpointed ReAct baseline, and the fact that single-step overhead inversion (520 > 240) is explicitly flagged in raw/ (#L166) as a formula inference rather than a measured run.
- **`V4_FORECAST_AS_FACT`**: Clean: neither original card nor Counsel presents future year/hardware/model forecasts as empirical facts.
- **`V5_CIRCULAR_FALSIFIER`**: FATAL on two counts: (1) Original card's falsification_condition ('在不增加复杂度的情况下...') tautologically immunizes the claim because any fault-tolerant state harness adds non-zero structural complexity over a bare single prompt. (2) The card ('selective-transfer-not-wholesale') explicitly negates the 'wholesale transfer' anti-pattern (replacing an LLM coding/open-task agent loop wholesale with static Game AI FSM/BT or forcing BT compilation onto stateless single-turn Q&A), which is concretely disproven in raw/ (v1 static execution fails coding task without LLM semantic replanning in session.md#L19; pure static BT lacks LLM capability in video notes #L26; single-step BT compilation incurs 520 > 240 overhead in benchmarks.md#L166). Counsel failed to propose splitting out conclusion/selective-transfer-not-wholesale--refuted into Auxiliary: refuted.

### Indictments
- **`IND-01` [`fatal` · `V1_CITATION_ENTAILMENT`]**: Original card claim anchored to raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11 and unanchored body scores ('评为 9/10 最适合；数学辅导 6/10 混合；创意写作/单次问答 1/10 不适合；GUI 插件/自动化也类似')
  - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11`
  - **Verbatim Quote**: "## 1. 已完成项目 A：behavior-tree-llm-BV18BFKzDETh  位置：`projects/behavior-tree-llm-BV18BFKzDETh/`  - 原片：BV18BFKzDETh，156.5 秒，852×480，无字幕轨，faster-whisper 转写 68 段。 - 技能：`skill/game-ai-behavior-tree-llm/`，AgentSkillsVault 结构容量分 10.0，安装到 tier0；自测 155/155 PASS。 - 评审：3 个独立模型 3 轮：R1 7.07/7.25/5.95（MEDIUM/MEDIUM/LOW）→ 修复 → R2 8.33/8.82/8.12 → 修复 → R3 9.36/9.29/9.20 一致 HIGH，0 P0/P1；另有对抗评审发现并修复 demo http 明文 Key 与 userinfo 绕过。 - 产物：14 页 PPT（check_deck PASS）；244.37 秒 1920×1080 Edge-TTS 口播片（verify PASS）；AI 小镇×宝可梦馆主 single HTML demo（Playwright 23/23 PASS + smoke ALL PASS + security PASS）；spec workbench；产品/技术手册与 5 角色清单；verify_all.py 11/11 PASS。 - 关键结论：行为树内核（BTStatus / Sequence / Selector / Decorator / Running / Tick）可作为确定性执行骨架；LLM 只做慢规划/编译；Jev 式 Noul/Choice/Score 做快判断。"
  - **Defect Proof**: session.md#L3-L11 is a deliverable checklist for Project A containing zero cross-task selection comparison; meanwhile the numeric ratings ('9/10', '6/10', '1/10') and 'GUI 插件' asserted in the card body are completely absent from session.md#L24-L28 and all raw/ files.
  - **Counterexample / Missing Test**: Purge session.md#L3-L11 and unanchored 9/10, 6/10, 1/10 ratings; anchor strictly to verified benchmark and session lines.
- **`IND-02` [`fatal` · `V2_OMITTED_COUNTEREVIDENCE`]**: Original card task-selection boundary omitting ReAct 100% pass-rate parity across 5 of 7 multi-tool benchmark scenarios
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L84-L97`
  - **Verbatim Quote**: "| `happy_path` | ReAct | 100% (5/5) | 4.00 | 1320.0 | 4.00 | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `happy_path` | BT | 100% (5/5) | 1.00 | 520.0 | 1.00 | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `transient_tool_failure` | ReAct | 100% (5/5) | 6.00 | 2340.0 | 6.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `transient_tool_failure` | BT | 100% (5/5) | 1.00 | 520.0 | 1.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `tool_crash` | ReAct | 0% (0/5) | 5.00 | 1800.0 | 5.00 | 0.00 (0/5) | 1.00 (5/5) | 0.00 (0/5) | 5/5 一致 | | `tool_crash` | BT | 100% (5/5) | 1.00 | 520.0 | 2.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `test_failure_replan` | ReAct | 100% (5/5) | 7.00 | 2880.0 | 7.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `test_failure_replan` | BT | 100% (5/5) | 2.00 | 1180.0 | 3.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `user_interrupt_preemption` | ReAct | 100% (5/5) | 3.00 | 900.0 | 3.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `user_interrupt_preemption` | BT | 100% (5/5) | 1.00 | 520.0 | 3.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `long_loop_budget` | ReAct | 0% (0/5) | 6.00 | 2340.0 | 6.00 | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `long_loop_budget` | BT | 100% (5/5) | 1.00 | 520.0 | 12.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `persistent_tool_failure` | ReAct | 100% (5/5) | 4.00 | 1320.0 | 4.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 | | `persistent_tool_failure` | BT | 100% (5/5) | 1.00 | 520.0 | 1.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |"
  - **Defect Proof**: Omits controlled data showing that even across multi-tool workflows, pure ReAct achieves 100% (5/5) pass parity in 5 of 7 scenarios (happy_path, transient_tool_failure, test_failure_replan, user_interrupt_preemption, persistent_tool_failure), while non-multi-tool categories (creative writing, companion chat, single-turn translation/Q&A, fixed DAG) have zero executed runs in bench.py.
  - **Counterexample / Missing Test**: Execute multi-task empirical benchmarks covering single-turn Q&A, open creative writing, fixed DAGs, and multi-tool loops under real LLM billing.
- **`IND-03` [`scope_leak` · `V3_SCOPE_SUBJECT_INFLATION`]**: Original multi-paradigm claim ('打分选择 BT/FSM/Utility/GOAP') and Counsel's proposed_claim ('游戏 AI（尤指 BT 骨架）向 Agent 迁移须按任务结构选型...') generalizing beyond Mock-LLM BT and formula-inferred single-step cost
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L165-L170`
  - **Verbatim Quote**: "| “可审计/可复现” | **仅对确定性 Mock 支持** | 真实 LLM 计划输出仍可能波动；需要 `compile_tree` 校验与回归测试兜底 | | “BT 骨架适合固定多工具流程” | **支持条件性结论** | 保留“步骤可枚举、需恢复/抢占/成本控制”的适用范围；单步简单任务下 BT 初始计划 520 大于 ReAct 单步 240（公式推断，非实测项） |  ## 局限  1. **Mock 不是真 LLM**：场景策略与故障处理都由确定性 Mock LLM 编码，未测真实模型的规划质量、幻觉、JSON 失败、工具参数错误或提示词敏感性。两引擎共享同一任务知识，因此结论只反映执行骨架成本与恢复机制。"
  - **Defect Proof**: raw/ contains zero Agent implementation or benchmark of FSM, Utility AI, or GOAP, uses only a deterministic Mock LLM, and explicitly marks the single-step overhead inversion (520 > 240) as '公式推断，非实测项' rather than an executed measurement. The conditional Truth Core claim must explicitly state its Mock-LLM BT and formula-estimate scope limits.
  - **Counterexample / Missing Test**: Real-LLM empirical benchmarks of FSM, GOAP, and Utility Agent routers plus measured tokenizer/latency data on single-step Q&A and creative tasks.
- **`IND-04` [`fatal` · `V5_CIRCULAR_FALSIFIER`]**: Unsplit negated anti-pattern in conclusion/selective-transfer-not-wholesale (Counsel omitted splitting out wholesale static Game AI FSM/BT transfer into conclusion/selective-transfer-not-wholesale--refuted as Auxiliary: refuted)
  - **Span**: `raw/sessions/2026-12-19-game-ai-to-agent-session.md#L19-L28`
  - **Verbatim Quote**: "- 场景 B single HTML 小游戏（`demos/demo_html_game.py`）：写文件工具第一次 file lock 失败重试 → v1 测试报 missing(score, restart) → 触发 replan → LLM 生成 v2 计划热替换 → patch → 测试 Running→PASS → 交付真实产物 `demos/out/snake.html`；LLM 调用 2 次、replans=1。 - 场景 C 中断与回滚（`demos/demo_interrupt_rollback.py`）：Selector 每 tick 从 0 重评估，第 3 tick 高优先级 interrupt 分支抢占正在 Running 的长任务并清 scratch；坏计划 hot_swap 后工具崩溃 → 自动回滚 last_known_good 旧树 + 黑板恢复，下一 tick 旧树正常完成。 - 验收：`tests/test_demo.py` → TOTAL 32 checks PASSED；`run_demo.py` 生成 `out/trace-report.html`（Playwright 校验 0 console error）。 - 一项重要踩坑（已写入 agent-sink）：异常回滚只恢复黑板不 reset 树索引 → Sequence._idx 仍停在崩溃子节点，下一 tick 会跳过已回滚步骤；修复为同时 reset root 与 last_known_good。  ## 3. 能力矩阵摘要（详见 reports/deep-research-game-ai-for-agents.md 与 projects/agent-bt-loop-demo/CAPABILITY_MATRIX.md）  - 最适合 BT 骨架：长任务研究/每日简报、代码/HTML 技术开发循环、浏览器自动化、客服/教务多轮流程、实时游戏 NPC。 - 混合：数学辅导 personal agent（多工具+验算+可打断时有增益；单次纯问答不适合）、开放研究（BT 只做外层护栏）。 - 不适合：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程。"
  - **Defect Proof**: The card explicitly negates the 'wholesale transfer' anti-pattern (replacing an LLM coding/open-task agent loop wholesale with static Game AI FSM/BT trees or forcing BT skeletons across all Agent tasks). Concrete raw/ evidence refutes wholesale static transfer: in coding loop demo_html_game.py (#L19), static v1 tree execution fails acceptance ('missing(score, restart)') and requires dynamic LLM semantic replanning ('LLM 生成 v2 计划热替换') to pass; pure traditional BT lacks open semantic capability (2026-12-17-behavior-tree-video-bv18bfkz.md#L26); and #L27-L28 documents task classes where wholesale BT fails fit (single-turn Q&A, creative writing, companion chat, fixed DAG). Counsel failed to propose preserving this disproven dead-end as Auxiliary: refuted ('conclusion/selective-transfer-not-wholesale--refuted').
  - **Counterexample / Missing Test**: Judge MUST split out conclusion/selective-transfer-not-wholesale--refuted (status: refuted) capturing the disproven anti-pattern of wholesale transfer of static Game AI FSM/BT to replace an LLM coding/open-task agent loop or wrap all tasks indiscriminately.
- **`IND-05` [`fatal` · `V5_CIRCULAR_FALSIFIER`]**: Original card tautological falsification_condition ('若出现一种统一架构能在不增加复杂度的情况下同时服务开放创意任务与严格多工具长任务...') and quantitative single-turn overhead refuting wholesale BT transfer
  - **Span**: `raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L49-L54`
  - **Verbatim Quote**: "| ReAct 第 k 次调用 | `180 + 60 × min(k-1, 5) + 60` | 180 system/tool schema + 历史观察（最多 5 步，每步 60）+ 60 输出 | | BT 初始计划 | `520` | 180 base + 200 树 DSL 说明 + 80 goal/state + 60 计划 JSON 输出 | | BT 重规划 | `660` | 初始计划 520 + 140 失败报告/状态差量 | | BT 总估算 | `520 + (llm_calls-1) × 660` | 只按调用次数套公式 |  ReAct 第 1–7 次调用分别为：`240, 300, 360, 420, 480, 540, 540`。"
  - **Defect Proof**: First, '在不增加复杂度的情况下' makes the original falsifier circular because any unified fault-tolerant architecture adds structural overhead relative to a bare single-turn call. Second, the benchmark's cost model (#L49-L54 and #L166) quantifies why wholesale BT transfer onto single-step stateless tasks is counter-productive: upfront tree-DSL specification (+200) and plan JSON compilation inflate initial cost to 520 token proxy versus 240 for a single ReAct step (+116.7% overhead), providing quantitative evidence for the split conclusion/selective-transfer-not-wholesale--refuted card.
  - **Counterexample / Missing Test**: Replace '在不增加复杂度的情况下' with concrete net success/cost/latency metrics across mixed task suites and anchor the single-step overhead regression in conclusion/selective-transfer-not-wholesale--refuted.

## 3. Seat 1b — Bounded Counsel Rebuttal

- *(No rebuttal round executed)*

## 4. Seat 3 — Epistemic Judge Ruling

- **Final Adjudicated Claim**: 传统游戏 AI（现仅实测 Mock 基准下 BT 骨架）向 Agent 迁移须按任务结构选型，仅在需恢复或限预算多工具流程占优
- **Verdict**: `conditional` (confidence: `high-inference`)
- **Scope Boundary**: 定量实证仅覆盖确定性 Mock LLM 下 BT 骨架对比无快照纯 ReAct 的 7 个多工具场景（70 次运行）：BT 仅在需进程内崩溃快照回滚（tool_crash 5/5 vs 0/5）与受严格调用预算约束（long_loop_budget 5/5 vs 0/5，受共享参数 llm_call_budget=6 决定）两类任务结构下取得通过率净胜，其余 5 个多工具场景纯 ReAct 同样 5/5 通过（BT 仅降低调用次数，中断场景两者同为 3 tick）。严格排除与边界：(1) 单步无状态简单问答下 BT 初始计划开销高于单步 ReAct（520 > 240 token proxy）属于假设公式推断而非真实 tokenizer 实测；(2) 排除开放创意写作、陪伴聊天、单次翻译/问答与纯固定 DAG（开放研究仅适合以 BT 作最外层预算/中断护栏），但这些非多工具类别的排除目前基于定性能力矩阵而非实测基准；(3) raw/ 尚未在 Agent 上实测 FSM、GOAP 或 Utility AI 的跨范式路由对照，亦未剔除原卡正文中无出处的“9/10、6/10、1/10”主观打分之外推。
- **Surviving Fatal Indictments**: IND-01, IND-02, IND-04, IND-05
- **Verified Evidence Spans**: raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28, raw/documents/2026-12-19-traditional-game-ai-sources.md#L8-L10, raw/documents/2026-12-19-traditional-game-ai-sources.md#L30-L30, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L17-L20, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L49-L54, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L84-L97, raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L165-L170
- **Stricken False-Entailment Spans**: raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11

### Judicial Rationale

依据司法四律裁定：(1) 按第一律剔除原卡错配引用 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11（IND-01：仅为项目 A 视频/PPT/HTML 交付物清单，无任何跨任务选型对比，且原卡正文中 9/10、6/10、1/10 打分在 raw/ 中无锚点），保留有效能力矩阵摘要（session.md#L24-L28）与游戏 AI 范式分工基础文献（traditional-game-ai-sources.md#L8-L10、#L30-L30），并补入 70 次受控基准与成本模型证据（benchmarks.md#L17-L20、#L49-L54、#L84-L97、#L165-L170）；(2) 按第二律，IND-01、IND-02（遗漏纯 ReAct 在 5/7 多工具场景 100% 通过）、IND-04 与 IND-05（原卡证伪条件中“在不增加复杂度的情况下”构成同义反复自免疫）全部存活，主卡降级为 conditional（high-inference），限定于已实测的 Mock 基准 BT 骨架选型边界并修复可证伪条件；(3) 按第四律（Selective Rule Negating Tested Dead-End Anti-Pattern），针对该卡显式否定的“全盘照搬（wholesale transfer）”反模式——即企图以刚性静态游戏 AI FSM/BT 整套替代 LLM 编程/开放任务 Agent 循环或无差别强套于单步简单问答——raw/ 已存在确凿反例证据，故强制拆分并写入 Auxiliary: refuted（slug_suffix: "refuted"，do_not_assert: true）予以永久封存警示。
