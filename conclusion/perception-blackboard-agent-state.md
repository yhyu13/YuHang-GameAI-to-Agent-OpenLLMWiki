---
type: conclusion
claim: "确定性 Mock 多工具故障恢复任务中，外置内存黑板与执行树同步快照回滚可消除崩溃内存脏状态（独立感知层待实证）"
status: conditional
confidence: high-inference
scope_boundary: "仅适用于含多步工具调用、跨 tick 异步推进与故障崩溃回滚（干净工作态验收）需求的任务流程，实测支撑限于确定性 Mock LLM 受控基准的 tool_crash 场景（BT Runtime 恢复 tick 前内存黑板快照并同步重置执行树索引，以 5/5 达成 scratch=None 无脏状态通过，而无快照纯 ReAct 仅把异常当作观察继续循环导致 5/5 残留 scratch=dirty）。严格排除与边界：(1) 显式排除单步无状态短问答、单次翻译/事实分类与短陪伴对话——此类场景无跨步状态恢复需求，外置结构化黑板与执行树协议只会增加额外 schema 同步与初始计划编译开销；(2) Runtime 黑板回滚仅覆盖进程内内存键值状态，无法撤销磁盘写入（如 ARTIFACT.write_text）、网络请求或数据库变更等外部 I/O 副作用（须另配幂等键或补偿动作）；(3) 原卡主张的独立“感知层（带来源与时效 TTL 的事实归一化）”仅具 Unreal Engine AIPerception+Blackboard+EQS 文档摘要级概念类比，在 raw/ 中无任何 Agent 侧代码实现或消融实验；(4) 尚未在真实长上下文 LLM messages 对话历史或带单层 JSON state checkpoint 的现代 ReAct 基线下做对照实测。"
evidence_sources:
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L88-L89]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L125-L130]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L175]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28]]"
evidence_hashes:
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52:4eb8f7eacba408ca1cd2a28d3abe3e01aae4448a812913af9581b53d0cc2040b"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L88-L89:eff6b5612b963f287f89419cf0c07bb4caa526bf2a8fe57c38e645c813f349a9"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L125-L130:698258a362503652b0808c939b2b0fef5693888de4aee660886a6c3ab912e764"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L170-L175:9dd49cb40e3fca9f30498e72058818bd4203ed6b23e6e11a115e089b85955d4c"
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L27-L28:c9eb552c27533456822e701d8adcee7905d11ef9325ba822ad0cb131bbfde92d"
related_entities:
  - "[[entity/perception-system]]"
  - "[[entity/blackboard-architecture]]"
  - "[[entity/behavior-tree]]"
  - "[[entity/ai-director]]"
falsification_condition: "在包含工具异常崩溃、外部副作用补偿与干净工作态验收的真实 LLM 多工具长任务四臂消融实验中，若直接依赖对话历史 messages 或“标准 ReAct + 单层轻量 JSON 状态字典 checkpoint”（无需拆分为感知、黑板、执行树多层架构）在无脏状态恢复率、可回放审计性与上下文成本上均不劣于外置黑板加执行树同步回滚方案，则此条件性结论失效。"
strongest_dissent: "外置黑板与 LLM 对话历史 messages 极易产生双源状态不一致（双套真相）与同步负担；在多数真实 Agent 工程中，直接对单层结构化 JSON state 做事务快照（checkpoint）即可消除工具崩溃的内存脏状态，无需引入传统游戏 AI 完整的“感知—黑板—行为树”多层重型抽象。"
debate_ref: "debates/perception-blackboard-agent-state.md"
updated: 2026-12-29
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

### 三席辩论裁决摘要 (Pro-Forum Tribunal Verdict)
- **裁决状态**: `conditional` (`epistemic_zone: truth_core`, `confidence: high-inference`)
- **适用边界 (scope_boundary`)**: 仅适用于含多步工具调用、跨 tick 异步推进与故障崩溃回滚（干净工作态验收）需求的任务流程，实测支撑限于确定性 Mock LLM 受控基准的 tool_crash 场景（BT Runtime 恢复 tick 前内存黑板快照并同步重置执行树索引，以 5/5 达成 scratch=None 无脏状态通过，而无快照纯 ReAct 仅把异常当作观察继续循环导致 5/5 残留 scratch=dirty）。严格排除与边界：(1) 显式排除单步无状态短问答、单次翻译/事实分类与短陪伴对话——此类场景无跨步状态恢复需求，外置结构化黑板与执行树协议只会增加额外 schema 同步与初始计划编译开销；(2) Runtime 黑板回滚仅覆盖进程内内存键值状态，无法撤销磁盘写入（如 ARTIFACT.write_text）、网络请求或数据库变更等外部 I/O 副作用（须另配幂等键或补偿动作）；(3) 原卡主张的独立“感知层（带来源与时效 TTL 的事实归一化）”仅具 Unreal Engine AIPerception+Blackboard+EQS 文档摘要级概念类比，在 raw/ 中无任何 Agent 侧代码实现或消融实验；(4) 尚未在真实长上下文 LLM messages 对话历史或带单层 JSON state checkpoint 的现代 ReAct 基线下做对照实测。
- **辩论回执**: [[debates/perception-blackboard-agent-state.md]]
- **裁决理由**: 依据司法四律裁定：(1) 按第一律严格剔除两条不蕴含/错配引用——raw/documents/2026-12-17-behavior-tree-video-bv18bfkz.md#L13-L16（IND-01：仅定义游戏节点 tick/Sequence/Selector，只字未提感知层、黑板或 Agent 状态）与 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L22（IND-02：仅为单臂 BT+Blackboard 演示记录，既未实现带来源/时效归一化的独立感知层，也无任何对比扁平 messages 历史的对照实验），同时保留 UE 感知/黑板/EQS 基础架构文献来源（traditional-game-ai-sources.md#L49-L52）并锚定至受控基准 tool_crash 实测与任务边界证据（benchmarks.md#L88-L89、#L125-L130、#L170-L175，session.md#L27-L28）；(2) 按第二律，四项致命指控（IND-01~IND-04）均存活，禁止裁定 verified；将原卡未经证实的三层普适断言收缩为 conditional（high-inference），在标题主张中如实剥离尚未实证的独立感知层并限定于确定性 Mock 多工具故障恢复的内存态黑板+执行树同步快照回滚，且在 scope_boundary 中显式区分多步异步/崩溃回滚适用任务与单步无状态短问答排除边界及外部 I/O 不回滚局限。
