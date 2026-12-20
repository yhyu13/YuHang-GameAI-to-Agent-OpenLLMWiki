# Deep Research：传统游戏 AI → 现代 Agent，什么值得搬、什么不该搬

日期：2026-12-19 · 范围：传统游戏 AI 的决策、环境交互、感知、节奏/叙事机制，以及如何映射到 LLM Agent 运行时。
来源级别：检索摘要 + 我们的可运行 demo + 公认真实资料（见文末与 raw 文件）。未做逐页全文抓取与受控 benchmark 对比，因此推断类结论标注 high-inference。

## 0. 先回答直觉：对，但需要精确化

你的直觉——"传统游戏 AI 里关于固定任务、环境交互、感知等研究出来的、能让 NPC 和游戏变得生动的东西，对现在的 Agent 应该有作用"——**方向成立**。更准确的表述是：

> 可迁移的不是某个具体算法或引擎实现，而是传统游戏 AI 在**帧预算 / 可信度 / 设计师控制**三重约束下总结出的「约束下的可信行为工程」：确定性执行、状态外置、感知归一、环境可交互对象（smart objects/affordance）、打分选路、节奏治理与失败恢复。

最值得立刻迁移的四条线：
1. **Behavior Tree 执行骨架**（Running 跨 tick、Selector 每 tick 重评估抢占、Retry/Decorator、hot-swap/rollback）→ 我们的 agent-bt-loop-demo 已跑通 3 个场景、32 项断言。
2. **Smart Objects / Smart Terrain / Affordance → Agent 工具协议与环境槽位**：工具/环境声明前置条件、效果、占用与可用性，按状态动态暴露。
3. **Perception + Blackboard + EQS/Utility → 结构化观察、工作态与打分选路**：避免把上下文烂成聊天记录；工具/模型/文件选择可审计。
4. **AI Director / Needs & Schedules / Storylets → 预算与节奏治理、守护任务、按状态解锁技能片段**：让长任务 Agent 有"体感"与可控节奏。

最不该照搬的：游戏引擎耦合实现、把开放语义/创意写死成树节点、把对话聊天塞进状态机、没有 Running/抢占需求却上 BT。

## 1. 传统游戏 AI 全景（六条线）

| 范式 | 原始问题 | 核心原语 | 现代 Agent 对应物 | 关键来源 |
|---|---|---|---|---|
| FSM / HFSM | 少数互斥状态的行为切换 | 状态、事件、迁移 | 会话/工单状态、显式阶段字段 | 综述 A1、GDC Halo 2 B1 |
| Behavior Tree | 模块化、可复用、每 tick 可重评估的行为组合 | Success/Failure/Running、Sequence/Selector/Decorator、Tick 脉冲 | 确定性 Agent Loop 骨架（工具执行、重试、抢占、回滚） | 原片 B2、PORTAL B6、UE B3 |
| GOAP / HTN（规划） | 运行时组合动作达成目标 / 层次化任务分解 | 前置条件+效果、动作库、任务分解方法 | LLM plan/replan 生成计划；compile 校验；失败保旧树 | F.E.A.R. C1/C2、HTN C3、AIIDE 混合 B8 |
| Utility AI / EQS | 连续偏好打分与空间/候选选择 | 考虑项、效用曲线、打分排序 | 工具/模型路由、优先级与风险打分、Jev Score | IAUS C4/C5、UE EQS B4 |
| Smart Objects / Smart Terrain / Affordance / Perception / Blackboard | 环境交互声明、区域槽位、感知归一、共享状态 | affordance 槽位、前置条件、刺激、黑板键 | 工具目录（precondition/effect/占用）、动态可用工具集、带来源时效的 observation、结构化 working memory | The Sims D1、SEAL D2、UE B3/B4、F1/F2 |
| AI Director / Drama Manager / Storylets / Needs & Schedules | 体验节奏、内容解锁、驱动力与作息 | 观测→调节、quality 条件片段、需求衰减 | orchestrator/预算与重试治理、heartbeat/自检、按状态解锁技能/案例片段 | L4D E1、Drama Manager E2、Emily Short E3、The Sims D1 |

（另：导航/寻路/steering/crowd 是游戏 AI 的另一条成熟线，A1/A3；Agent 侧对应路径规划/浏览器导航/队列调度，本仓库暂只旁注，不展开。）

### 术语澄清：GTOS / GAOS？
你提到的 "GTOS 还是 GAOS" 不是游戏 AI 领域常见标准缩写；最相近的是 **GOAP**（Goal-Oriented Action Planning）与 **GAS**（Gameplay Ability System，Unreal 的技能/效果系统）/ **Utility AI** / **HTN**。本报告按 GOAP/HTN/Utility/技能系统这组概念覆盖；若你指的是其他具体系统，可在后续迭代补卡片。

## 2. 逐项映射：游戏 AI 原语如何补 LLM Agent 的短板

### 2.1 Behavior Tree → 执行骨架（已实证）
- 原片 BV18BFKzDETh（156.5 秒）给出最小内核：BTStatus 三态、抽象 BTNode.tick、Sequence（逻辑与/失败短路）、Selector（逻辑或/优先级）、Condition/Action、RepeatForever/Inverter、CombatAI 树、setInterval 心跳。
- 原片不含 LLM；我们扩展为「LLM planner 只在 plan/replan 产出树 JSON → compile_tree 白名单/深度/节点数校验 → 每 tick 确定性执行 → 失败重试/回滚或 replan 热替换」。
- 实测（projects/agent-bt-loop-demo，32 checks PASS）：
  - 场景 A 数学辅导：工具瞬时失败 2 次被 Retry 接住；计算后端崩溃触发黑板快照 + 树索引重置回滚；异步计算 Running 跨 tick；验算后作答 20%；LLM 仅 1 次。
  - 场景 B single HTML 贪吃蛇：写文件工具瞬时失败重试；v1 测试报 missing(score, restart)→触发 replan→LLM 产出 v2 计划热替换→patch→测试 Running→PASS→交付 snake.html；LLM 仅 2 次。
  - 场景 C：Selector 每 tick 从 0 重评估，中断分支抢占长任务 Running；坏计划 hot_swap 后崩溃→自动回滚 last_known_good + 黑板恢复→旧树下一 tick 正常完成。
- 结论：BT 是 Agent 执行骨架的好候选；LLM 负责开放语义规划与重规划，不逐 tick 调用。

### 2.2 Smart Objects → Agent 工具协议
- 游戏侧：The Sims 物件自身携带可交互性/状态/槽位，角色按需求选择（D1）；SEAL/annotated environments 讨论环境标注（D2）；SimGrammar 显式建模 smart-objects（D3）。
- Affordance（Gibson）提醒：可用性 = 对象 × 行动者能力；工具不仅要"有 schema"，还需声明何时可用、调用后世界如何变化。
- Agent 映射：工具目录应包含 name、description、args 类型/范围、preconditions、effects、占用/并发约束；按权限/锁/环境状态动态过滤；校验器/评分器依赖这些声明工作。
- 相关证据：UE 的 Blackboard + Perception + EQS 把环境发现与评分和 BT 解耦（B3/B4/F1/F3）。

### 2.3 Smart Terrain → 环境槽位与租约
- 区域级 smart object：可坐/可躲/可用机器/可用目录/可用服务端点/可用沙箱端口等"去哪儿做"的候选；agent 查询环境注册表并占用（lease/lock），完成释放。
- 多 agent 场景下即"环境槽位调度"：避免两个 agent 抢同一文件锁/端口/测试环境；对应游戏里的容量/占用状态。

### 2.4 Perception → 规范化观察（来源 + 时效 + 置信度）
- 游戏 AIPerception：视觉/听觉刺激带范围、遮挡、遗忘；写入黑板供 AI 读取。
- Agent 侧：工具输出、网页状态、文件变化、用户消息、测试失败都应归一化为结构化 observation（source、time、ttl、confidence）；过期事实不能当现况；环境变化事件可触发重规划/抢占。
- 反面：把原始工具输出无限堆进对话上下文——不可回滚、难审计、上下文腐烂。

### 2.5 Blackboard → 工作记忆/状态快照
- 游戏：所有节点共享 Blackboard keys；集中状态可被 Service 更新、Condition 读取。
- Agent：结构化 state/working memory；可快照回滚（我们 demo 在异常时同时恢复黑板快照与树索引）；保留核心键避免 LLM 生成的树写入脏状态（前一项目评审抓过 store_as:"hp" 类污染）。
- 边界：黑板不是聊天记录，也不是长期记忆（长期记忆/reflection 是另一层，如 Generative Agents 的 memory stream G1/G2）。

### 2.6 EQS / Utility AI → 打分选路
- Utility AI 用连续曲线替代二元条件（C4/C5）；EQS 对候选位置/对象做 Generator→Test→Score（B4/F3）。
- Agent 映射：模型路由、工具选择、风险/优先级、文件/分支定位都可用确定性打分器；Jev 式 Noul/Choice/Score 是同一思路的类型化 API；可减少每 tick LLM 决策与幻觉。

### 2.7 AI Director / Needs & Schedules / Storylets → 节奏与治理
- AI Director（Left 4 Dead，E1）：观测全局体验曲线，动态调事件密度/资源/难度；对应 Agent orchestrator 的预算管理、重试上限、上下文压缩与升级用户时机。
- Needs/Schedules（The Sims，D1）：需求衰减驱动活动选择；对应守护任务（安全审查、健康检查、反思、定时学习）与 heartbeat 调度。
- Storylets / quality-based narrative（E3）：按状态 quality 解锁内容片段；对应"按状态可用技能/案例库"，或 LLM 生成后审核入库的片段。
- 风险：Director 过度干预会不可预测；需可回放、可回滚、可审计。

## 3. 已落地资产（projects/）

| 项目 | 内容 | 证据 |
|---|---|---|
| behavior-tree-llm-BV18BFKzDETh | 视频→tier0 skill（容量分 10.0，selftest 155/155，3 模型 3 轮评审 R3 一致 HIGH 9.36/9.29/9.20，0 P0/P1）+ 14 页 PPT + 244 秒口播 MP4 + AI 小镇×宝可梦馆主 single HTML demo + workbench + 手册/ROLES + 评审/验收 | `projects/behavior-tree-llm-BV18BFKzDETh/docs/ACCEPTANCE.md` |
| agent-bt-loop-demo | 最小可移植 BT 内核 + AgentLoop + 3 个场景（数学辅导/HTML 小游戏/中断回滚）+ 32 项断言 + trace-report | `projects/agent-bt-loop-demo/README.md`、`tests/test_demo.py` |

## 4. 能力矩阵（详见 projects/agent-bt-loop-demo/CAPABILITY_MATRIX.md）

**实测校准（2026-12-20）**：受控 benchmark（70 次运行，Mock LLM）支持“BT 在崩溃恢复与 LLM 预算控制上占优”（35/35 vs 25/35；LLM 调用 40 vs 175），但成功路径两者都通过，不代表真实 LLM 语义/延迟优势。详见 [benchmark-react-vs-bt.md](benchmark-react-vs-bt.md) 与图表（[通过率](figures/benchmark_success_rate.svg)、[成本](figures/benchmark_cost.svg)）。

| 场景 | 跨 tick | 多工具 | 失败恢复 | 抢占 | 审计 | 开放语义 | BT 适配度 | 结论 |
|---|---|---|---|---|---|---|---|---|
| 长任务研究/每日简报 | ★★★ | ★★★ | ★★★ | ★★ | ★★★ | ★★ | 9/10 | 最适合 |
| 代码/HTML 开发 loop | ★★★ | ★★★ | ★★★ | ★★ | ★★★ | ★★ | 9/10 | 最适合 |
| 浏览器自动化/比价下单 | ★★★ | ★★★ | ★★★ | ★★★ | ★★★ | ★ | 9/10 | 最适合 |
| 客服/教务多轮流程 | ★★ | ★★★ | ★★★ | ★★ | ★★★ | ★ | 8.5/10 | 适合 |
| 数学辅导 personal agent | ★★ | ★★★ | ★★ | ★ | ★★ | ★★★ | 6/10 | 混合偏适合 |
| 开放研究/大重构 | ★★ | ★★ | ★★ | ★★ | ★★ | ★★★ | 5/10 | 混合（BT 只做外层护栏） |
| Single HTML 一次性小游戏（无测试无交付） | ★ | ★ | ★ | ★ | ★ | ★★★ | 3/10 | 偏不适合 |
| 创意写作/头脑风暴/聊天 | — | ★ | ★ | ★ | ★ | ★★★ | 1/10 | 不适合 |
| 单次翻译/事实问答/分类 | — | ★ | ★ | ★ | ★ | ★★★ | 1/10 | 不适合 |
| 实时游戏 NPC（原片场景） | ★★★ | ★★ | ★★ | ★★★ | ★★★ | ★ | 10/10 | BT 原生最适合 |
| 固定审批流/DAG | ★ | ★★ | ★★ | ★ | ★★★ | ★ | 4/10 | 用工作流引擎/DAG |

### 选型 6 问
① 步骤可枚举/编译成工具序列？ ② 需要跨 tick 异步 Running？ ③ 需要失败重试/降级/回滚？ ④ 会被用户/安全事件抢占？ ⑤ 需要审计且控制 LLM 调用成本？ ⑥ 多流程复用且要回归测试？
**≥6 分 → BT 骨架；3–5 分 → 混合（BT 外层护栏）；≤2 分 → 直接 LLM/普通函数。**

## 5. 反模式 / 什么时候会帮倒忙
1. 每 tick 调 LLM（成本/延迟失控，不可复现）。
2. 把开放推理写死成树节点（数学/写作/研究步骤随题而变）。
3. 用 BT 做纯对话循环（僵硬）。
4. 无失败恢复需求却上 Retry/回滚（徒增状态复杂度；DAG/普通脚本更合适）。
5. 无异步/抢占需求却上 BT（固定工作流引擎更清晰）。

## 6. 对直觉的结论
- 正确的部分：传统游戏 AI 的**感知归一、环境 affordance、状态外置、确定性执行、失败恢复、节奏治理**确实对应现在 Agent 最缺的工程面；它们不是过时玩具，而是被帧预算逼出来的可靠性工程。
- 需修正的部分：不能整体照搬（帧率耦合、写死开放语义、每个 NPC 状态机）；需要按任务结构选型，并做受控对照才能量化收益。

## 7. 开放问题（下一轮 Deep Research）
1. 对照实验：同一批多工具任务，纯 ReAct loop vs BT 骨架（含 retry/rollback/preempt）在成功率、token 成本、恢复时间上的量化差异。
2. Smart Object 协议 vs MCP tool schema：precondition/effect/lease 扩展的最小标准是什么？
3. Agent Director：预算/节奏治理的可解释算法与回放审计格式。
4. 感知时效机制：observation 的 TTL/置信度/冲突合并策略。
5. 如何把 Storylets/quality 条件用于技能片段解锁与审核入库（避免上下文膨胀）。

## 8. 主要来源（检索摘要级，详见 raw/documents/2026-12-19-traditional-game-ai-sources.md）
- Opponents and Worlds: Narrative Review of Game AI from FSM to BT and Utility Systems — Zenodo 22177856
- GDC 2005: Handling Complexity in the Halo 2 AI — Damian Isla — gamedeveloper.com
- F.E.A.R. GDC 2006: Three States and a Plan — Jeff Orkin
- Infinite Axis Utility System (IAUS) and Hierarchical State Machines — Dave Mark / Taylor & Francis
- Artificial Intelligence in The Sims — INRIA slides (smart objects)
- SEAL - Simple Entity Annotation Language; annotated environments
- UE Behavior Tree Quick Start / EQS Quick Start / AIPerception — Epic 官方文档
- Left 4 Dead AI Director (GDC 2009 / Drexel 课程存档)
- Drama Manager lecture (Drexel CS680) / Emily Short quality-based narrative
- HTN tutorial (UWA) / bevy_bae (GitHub)
- PORTAL / "Agents Play Thousands of 3D Video Games" arXiv:2503.13356
- Generative Agents arXiv:2304.03442 / AI Town github.com/a16z-infra/ai-town
- Procedural Knowledge Improves Agentic LLM Workflows — AAMAS 2026 DOI 10.65109/VEVZ5917
- A Neuro-Symbolic Framework for LLM-Driven Task Planning and Execution — DOI 10.3390/ai7100395
