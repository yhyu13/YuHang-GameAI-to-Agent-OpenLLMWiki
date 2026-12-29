---
type: conclusion
claim: "可用传统游戏 AI 静态 FSM/BT 全盘替代 LLM 编程与开放任务 Agent 循环，或无差别套用于单步简单问答"
status: refuted
confidence: fact
scope_boundary: "涵盖两类全盘照搬（wholesale transfer）反模式：(1) 在代码开发、测试修复与开放研究等需运行时语义生成与动态修补的 Agent 循环中，企图用纯静态传统游戏 AI 有限状态机（FSM）或固定行为树（BT）整套取代 LLM 规划/重规划闭环；(2) 不分任务复杂度，将树 DSL 编译与外置 BT 运行时无差别强套于单步无状态问答、单次翻译/事实分类与创意陪伴对话。"
lineage_parent: "conclusion/selective-transfer-not-wholesale"
superseded_by: "[[conclusion/selective-transfer-not-wholesale]]"
evidence_sources:
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L19-L19]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L26-L28]]"
  - "[[raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L26-L27]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L49-L54]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L134-L134]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166]]"
evidence_hashes:
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L19-L19:4d6cfdb6eb5258a9d72f4cd2ce0ac7543c709aa53f05c4e0757f0202840831d2"
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L26-L28:72fc8e53b4b27d27d6ce66bd93c11a7b3d4c30909537972a6fc15d51de32f5cc"
  - "raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L26-L27:54a0e2607666143fff0959e90f5ac75c92c4a420726284c13f58684e8ed4f596"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L49-L54:706d9f8025f0a52149d258e0f26e6065d76858548ae80a0edbe23fd00b95c3f8"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L134-L134:b5c7df09d755d7d46799e84943345044112cc1b483bb29020393fd7610e166c1"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L166-L166:d287862e0037a286e7e00bb28bbc5a9865ce6be5d72756943bf89932843591e1"
related_entities:
  - "[[entity/behavior-tree]]"
  - "[[entity/smart-objects]]"
  - "[[entity/utility-ai]]"
  - "[[entity/ai-director]]"
falsification_condition: "若不依赖 LLM 动态语义生成与运行时重规划的纯静态游戏 AI FSM/BT 能在需求开放或测试失败需语义打补丁的编程任务中独立通过验收，且在单步无状态简单问答中引入 BT 树 DSL 编译的初始 Token 与延迟开销低于单步直接调用，则对该反模式的证伪可被推翻。"
strongest_dissent: "工程团队常倾向于“一套确定性状态机/行为树跑所有任务”，期望用预置静态分支彻底替代运行时 LLM 决策以根除幻觉并统一技术栈，低估了开放任务状态空间的不可穷举性以及树 DSL 在简单任务上的固定启动税。"
counterexample: "raw/ 提供双重具体反例证伪“全盘照搬静态游戏 AI FSM/BT”：(1) 编程循环反例：在代码开发场景 demos/demo_html_game.py（session.md#L19）与受控基准 test_failure_replan（benchmarks.md#L134）中，初始静态 v1 行为树执行后验收失败（报 missing(score, restart)），纯静态树本身不含开放语义推理或代码修补能力（behavior-tree-video-bv18bfkz.md#L26），必须触发 pending_replan 调用 LLM 动态生成 v2 计划并热替换（hot-swap）才能通过测试交付 snake.html；(2) 单步任务开销倒挂反例：成本模型与校准表（benchmarks.md#L49-L54、#L166）显示，在单步无状态简单任务中强套 BT 骨架需额外注入树 DSL 说明与计划 JSON 编译，初始开销达 520 token proxy，较单步 ReAct 的 240 高出 116.7%，且能力矩阵（session.md#L27-L28）明确记录单次问答/翻译/分类与开放创意写作强套静态 BT 适得其反。"
debate_ref: "debates/selective-transfer-not-wholesale--refuted.md"
updated: 2026-12-29
---

# [AUXILIARY · DO NOT ASSERT AS FACT] 可用传统游戏 AI 静态 FSM/BT 全盘替代 LLM 编程与开放任务 Agent 循环，或无差别套用于单步简单问答

> **Epistemic Zone**: `auxiliary` (`status: refuted`, `do_not_assert: true`)
> **Lineage Parent**: [[conclusion/selective-transfer-not-wholesale]]
> **Debate Receipt**: [[debates/selective-transfer-not-wholesale--refuted.md]]

### 适用边界 (Scope Boundary)
涵盖两类全盘照搬（wholesale transfer）反模式：(1) 在代码开发、测试修复与开放研究等需运行时语义生成与动态修补的 Agent 循环中，企图用纯静态传统游戏 AI 有限状态机（FSM）或固定行为树（BT）整套取代 LLM 规划/重规划闭环；(2) 不分任务复杂度，将树 DSL 编译与外置 BT 运行时无差别强套于单步无状态问答、单次翻译/事实分类与创意陪伴对话。

### 可复现反例 (Reproducible Counterexample)
raw/ 提供双重具体反例证伪“全盘照搬静态游戏 AI FSM/BT”：(1) 编程循环反例：在代码开发场景 demos/demo_html_game.py（session.md#L19）与受控基准 test_failure_replan（benchmarks.md#L134）中，初始静态 v1 行为树执行后验收失败（报 missing(score, restart)），纯静态树本身不含开放语义推理或代码修补能力（behavior-tree-video-bv18bfkz.md#L26），必须触发 pending_replan 调用 LLM 动态生成 v2 计划并热替换（hot-swap）才能通过测试交付 snake.html；(2) 单步任务开销倒挂反例：成本模型与校准表（benchmarks.md#L49-L54、#L166）显示，在单步无状态简单任务中强套 BT 骨架需额外注入树 DSL 说明与计划 JSON 编译，初始开销达 520 token proxy，较单步 ReAct 的 240 高出 116.7%，且能力矩阵（session.md#L27-L28）明确记录单次问答/翻译/分类与开放创意写作强套静态 BT 适得其反。

### 裁决溯源 (Tribunal Split Rationale)
依据司法四律裁定：(1) 按第一律剔除原卡错配引用 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L3-L11（IND-01：仅为项目 A 视频/PPT/HTML 交付物清单，无任何跨任务选型对比，且原卡正文中 9/10、6/10、1/10 打分在 raw/ 中无锚点），保留有效能力矩阵摘要（session.md#L24-L28）与游戏 AI 范式分工基础文献（traditional-game-ai-sources.md#L8-L10、#L30-L30），并补入 70 次受控基准与成本模型证据（benchmarks.md#L17-L20、#L49-L54、#L84-L97、#L165-L170）；(2) 按第二律，IND-01、IND-02（遗漏纯 ReAct 在 5/7 多工具场景 100% 通过）、IND-04 与 IND-05（原卡证伪条件中“在不增加复杂度的情况下”构成同义反复自免疫）全部存活，主卡降级为 conditional（high-inference），限定于已实测的 Mock 基准 BT 骨架选型边界并修复可证伪条件；(3) 按第四律（Selective Rule Negating Tested Dead-End Anti-Pattern），针对该卡显式否定的“全盘照搬（wholesale transfer）”反模式——即企图以刚性静态游戏 AI FSM/BT 整套替代 LLM 编程/开放任务 Agent 循环或无差别强套于单步简单问答——raw/ 已存在确凿反例证据，故强制拆分并写入 Auxiliary: refuted（slug_suffix: "refuted"，do_not_assert: true）予以永久封存警示。
