---
type: conclusion
claim: "传统游戏 AI（现仅实测 Mock 基准下 BT 骨架）向 Agent 迁移须按任务结构选型，仅在需恢复或限预算多工具流程占优"
status: conditional
confidence: high-inference
scope_boundary: "定量实证仅覆盖确定性 Mock LLM 下 BT 骨架对比无快照纯 ReAct 的 7 个多工具场景（70 次运行）：BT 仅在需进程内崩溃快照回滚（tool_crash 5/5 vs 0/5）与受严格调用预算约束（long_loop_budget 5/5 vs 0/5，受共享参数 llm_call_budget=6 决定）两类任务结构下取得通过率净胜，其余 5 个多工具场景纯 ReAct 同样 5/5 通过（BT 仅降低调用次数，中断场景两者同为 3 tick）。严格排除与边界：(1) 单步无状态简单问答下 BT 初始计划开销高于单步 ReAct（520 > 240 token proxy）属于假设公式推断而非真实 tokenizer 实测；(2) 排除开放创意写作、陪伴聊天、单次翻译/问答与纯固定 DAG（开放研究仅适合以 BT 作最外层预算/中断护栏），但这些非多工具类别的排除目前基于定性能力矩阵而非实测基准；(3) raw/ 尚未在 Agent 上实测 FSM、GOAP 或 Utility AI 的跨范式路由对照，亦未剔除原卡正文中无出处的“9/10、6/10、1/10”主观打分之外推。"
supersedes:
  - "[[conclusion/selective-transfer-not-wholesale--refuted]]"
evidence_sources:
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L8-L10]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L30-L30]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L17-L20]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L49-L54]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L84-L97]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L165-L170]]"
evidence_hashes:
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28:74beb31153a227fae6e631f47da1fdb2a23e8f4753cce6f8344cbfb9d8ac03c6"
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L8-L10:15f0ede6d021f061c6108cef4196875422662571652146f674c5b6e6aa3da135"
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L30-L30:7fc902843e40728215c37b2dfb43ec781427d43b79393a8623766e5b9dbf5d51"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L17-L20:7625e403cae57e5628108fd98bd2a10bc140eae71159b0dce59752c05c3ceec6"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L49-L54:706d9f8025f0a52149d258e0f26e6065d76858548ae80a0edbe23fd00b95c3f8"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L84-L97:140ca479f84d63059c6ac5f239bc506878bf6d8e20d8f46c88dfae5c3b603a32"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L165-L170:452f796c881ca0bed38c20c1e5c3fb7278ed2740768476bf4dec0a7aeefae2d4"
related_entities:
  - "[[entity/behavior-tree]]"
  - "[[entity/smart-objects]]"
  - "[[entity/utility-ai]]"
  - "[[entity/ai-director]]"
falsification_condition: "在同时涵盖单步无状态问答、开放创意写作、固定 DAG 与多工具故障长循环的真实 LLM 混合基准测试中，若不按任务结构分流的单一架构（如统一带轻量检查点的通用 ReAct 循环，或统一全栈游戏 AI 混合骨架）在全任务集的验收通过率、真实 API Token/墙钟延迟成本及工程维护开销上均不劣于按任务特征选择性迁移方案，则此条件性选型规则失效。"
strongest_dissent: "按任务结构维护多套执行架构（部分走原生 ReAct、部分走 BT/FSM/Utility 编译器）会造成基础设施碎片化与团队心智切换成本；工程实践中统一采用带可选 checkpoint 与重试装饰器的单一原生 Agent 循环，往往比按任务打分裁剪传统游戏 AI 组件更具整体性价比。"
debate_ref: "debates/selective-transfer-not-wholesale.md"
updated: 2026-12-29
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

### 三席辩论裁决摘要 (Pro-Forum Tribunal Verdict)
- **裁决状态**: `conditional` (`epistemic_zone: truth_core`, `confidence: high-inference`)
- **适用边界 (scope_boundary`)**: 定量实证仅覆盖确定性 Mock LLM 下 BT 骨架对比无快照纯 ReAct 的 7 个多工具场景（70 次运行）：BT 仅在需进程内崩溃快照回滚（tool_crash 5/5 vs 0/5）与受严格调用预算约束（long_loop_budget 5/5 vs 0/5，受共享参数 llm_call_budget=6 决定）两类任务结构下取得通过率净胜，其余 5 个多工具场景纯 ReAct 同样 5/5 通过（BT 仅降低调用次数，中断场景两者同为 3 tick）。严格排除与边界：(1) 单步无状态简单问答下 BT 初始计划开销高于单步 ReAct（520 > 240 token proxy）属于假设公式推断而非真实 tokenizer 实测；(2) 排除开放创意写作、陪伴聊天、单次翻译/问答与纯固定 DAG（开放研究仅适合以 BT 作最外层预算/中断护栏），但这些非多工具类别的排除目前基于定性能力矩阵而非实测基准；(3) raw/ 尚未在 Agent 上实测 FSM、GOAP 或 Utility AI 的跨范式路由对照，亦未剔除原卡正文中无出处的“9/10、6/10、1/10”主观打分之外推。
- **辩论回执**: [[debates/selective-transfer-not-wholesale.md]]
- **辅助分拆卡片**: [[conclusion/selective-transfer-not-wholesale--refuted]] (`refuted`)
- **裁决理由**: 依据司法四律裁定：(1) 按第一律剔除原卡错配引用 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11（IND-01：仅为项目 A 视频/PPT/HTML 交付物清单，无任何跨任务选型对比，且原卡正文中 9/10、6/10、1/10 打分在 raw/ 中无锚点），保留有效能力矩阵摘要（session.md#L24-L28）与游戏 AI 范式分工基础文献（traditional-game-ai-sources.md#L8-L10、#L30-L30），并补入 70 次受控基准与成本模型证据（benchmarks.md#L17-L20、#L49-L54、#L84-L97、#L165-L170）；(2) 按第二律，IND-01、IND-02（遗漏纯 ReAct 在 5/7 多工具场景 100% 通过）、IND-04 与 IND-05（原卡证伪条件中“在不增加复杂度的情况下”构成同义反复自免疫）全部存活，主卡降级为 conditional（high-inference），限定于已实测的 Mock 基准 BT 骨架选型边界并修复可证伪条件；(3) 按第四律（Selective Rule Negating Tested Dead-End Anti-Pattern），针对该卡显式否定的“全盘照搬（wholesale transfer）”反模式——即企图以刚性静态游戏 AI FSM/BT 整套替代 LLM 编程/开放任务 Agent 循环或无差别强套于单步简单问答——raw/ 已存在确凿反例证据，故强制拆分并写入 Auxiliary: refuted（slug_suffix: "refuted"，do_not_assert: true）予以永久封存警示。
