# 传统游戏 AI → Agent 调研来源清单（2026-12-17 / 2026-12-19）

检索工具：Cindy Web Search（provider: deepseek 搜索结果摘要），未逐页抓取全文；每条的核验级别在行内标注。
按主题记录便于结论卡引用（行号链接指向本文件）。

## A. 总览与综述

- A1. Opponents and Worlds: A Narrative Review of Game AI from Finite-State Machines to Behavior Trees and Utility Systems — Zenodo record 22177856。摘要称游戏 AI 是 "believability engineering"，在帧预算、可信度优先于最优性、设计师控制三条约束下演化；决策线从 FSM → Behavior Tree → GOAP → Utility，现代 agent 是四者混合。https://www.zenodo.org/records/22177856/files/paper.pdf?download=1 （搜索摘要级）
- A2. 游戏 AI 三大约束：frame budgets、believability over optimality、designer control；技术家族：FSM（简单可调试）、BT（模块化/响应式重评估/可复用，Halo 2）、GOAP（F.E.A.R. 运行时组合计划）、Utility（连续评分/需求曲线）。同 A1。（搜索摘要级）
- A3. 现代游戏 AI 导航线：A-star、steering behaviors、crowds、navmesh；在帧预算内把最优性换成"够好用"。（搜索摘要级）

## B. 行为树（Behavior Trees）

- B1. GDC 2005 Proceedings: Handling Complexity in the Halo 2 AI — Damian Isla, Game Developer 存档。行为树在 Halo 2 用于替换/组织复杂行为，文章讨论行为树结构修改与复用。https://www.gamedeveloper.com/programming/gdc-2005-proceeding-handling-complexity-in-the-i-halo-2-i-ai （搜索摘要级）
- B2. 原片 BV18BFKzDETh（本仓库 raw 视频笔记）：BTStatus 三态、BTNode.tick、Sequence/Selector、Condition/Action、RepeatForever/Inverter、CombatAI、setInterval 心跳。（本地转写级）
- B3. UE Behavior Tree Quick Start（Epic 官方中文文档 5.4）：行为树配合 AIPerception Component（AI视觉配置等）与 Blackboard/EQS 使用。https://dev.epicgames.com/documentation/unreal-engine/behavior-tree-in-unreal-engine---quick-start-guide?application_version=5.4&lang=zh-CN （官方文档摘要级）
- B4. UE EQS Quick Start：行为树执行 EQS Query 并更新 Blackboard Key（如 MoveToLocation），把"环境查询/评分选点"与行为树决策解耦。https://dev.epicgames.com/documentation/unreal-engine/environment-query-system-quick-start-in-unreal-engine （官方文档摘要级）
- B5. py_trees_ros 教程：装饰器/复合节点在 tick 内反复评估子节点处理 Running；树形动作常要求排他。https://py-trees-ros.readthedocs.io/en/devel/tutorials.html （文档级，前一项目已引用）
- B6. arXiv:2503.13356 "Agents Play Thousands of 3D Video Games"（PORTAL 项目页 portalsite.pages.dev）：把行为树写成 DSL，让 LLM 生成/评估行为树，节点可含纯规则节点与神经节点。https://arxiv.org/abs/2503.13356 （论文摘要/项目页级，前一项目已引用）
- B7. arXiv:2604.16222 Text2BT（CoG 2026，搜索摘要称面向 3D 虚拟角色的行为树生成）；arXiv:2505.14738 "Behavior Trees for LLM" 综述方向（前次检索记录）。（搜索摘要级）
- B8. AIIDE 2018 HTN + BT 混合（DOI 10.1609/aiide.v14i1.13022）：HTN 负责宏观规划，BT 负责反应式执行。（前次检索记录）

## C. GOAP / HTN / Utility AI

- C1. F.E.A.R. 的 GOAP 由 Jeff Orkin（Monolith / MIT Media Lab）在 GDC 2006 "Three States and a Plan: The A.I. of F.E.A.R." 提出；搜索命中讲义/PDF 镜像与佐治亚理工课程页面 "Plans are worthless, but planning is everything"（引用该案例）。https://faculty.cc.gatech.edu/~surban6/2016-cs4731/lectures/2016_06_16_DecisionMaking_Planning.pdf （搜索摘要级）
- C2. GOAP 来自 STRIPS 式规划：动作有前置条件/效果，运行时把动作组合成达成目标的计划；F.E.A.R. 用它产生小队与个体战术行为。（搜索摘要级）
- C3. HTN（Hierarchical Task Network）：把复合任务分解为子任务，适合游戏 AI 的层次化任务规划；中文教程（UWA 社区 "游戏AI行为决策——HTN（分层任务网络）"https://blog.uwa4d.com/archives/Usparkle_HTN.html）；开源实现 bevy_bae（Rust HTN 游戏 AI 规划器）https://github.com/janhohenheim/bevy_bae/ 。（搜索摘要级）
- C4. Utility AI：Dave Mark 的 "Infinite Axis Utility System and Hierarchical State Machines"（Taylor & Francis 章节，2022+, David Wooldridge 条目）与 GDC 2010 起的 Utility 体系；用连续评分曲线而非二元条件决定行为权重。https://www.taylorfrancis.com/chapters/edit/10.1201/9781003324102-18/infinite-axis-utility-system-hierarchical-state-machines-david-wooldridge （搜索摘要级）
- C5. Utility AI 可通过 context/cost/latency/confidence 等维度对候选项评分选优（如 .NET UtilityAi 库：https://github.com/mrrasmussendk/UtilityAi ）；说明 Utility 思路已被迁移到后端编排选路。（搜索摘要级）
- C6. 决策四范式分工（A1 结论）：FSM 管简单状态；BT 管模块化反应式执行；GOAP/规划器管运行时战术组合；Utility 管连续偏好/细微差别；现代 agent 是混合体。

## D. Smart Objects / Smart Terrain / Affordance

- D1. "Artificial Intelligence in The Sims"（INRIA 讲义 slides）：The Sims 的 AI 架构与 smart objects 概念（物件本身携带可交互/广告信息，角色按需求选择物件）。（The Sims smart objects 检索命中：https://team.inria.fr/imagine/files/2014/10/sims-slides.pdf ）
- D2. Simon's "smart objects" / "smart terrain"：环境中的物件/区域带信息与交互能力，agent 通过与环境的 affordance 交互而非硬编码全部流程；SEAL（Simple Entity Annotation Language）讨论对感知环境做标注；core.ac.uk "annotated environments"。（搜索摘要命中：https://nccastaff.bournemouth.ac.uk/eanderson/docs/sealPaperPreprint.pdf 、https://core.ac.uk/download/9599274.pdf ）
- D3. SimGrammar 项目 yoheinakajima/simgrammar 的 mechanics 数据里有 smart-objects.yaml 与 storyteller-director.yaml，显示现代 LLM/simulation 项目正在把 smart objects 与 director 机制显式建模为机制模块。https://github.com/yoheinakajima/simgrammar/blob/main/data/mechanics/smart-objects.yaml （搜索摘要级）
- D4. Affordance 源自 J.J. Gibson 生态心理学：环境向行动者"提供"的行动可能性；游戏 AI 把 affordance 工程化为 smart object 的交互槽位/前置条件。（搜索摘要级）
- D5. 结合 B3/B4：UE 侧对应物是 Blackboard + Perception + EQS（环境查询评分），把"环境可交互对象与感知"从决策逻辑中拆分。

## E. AI Director / Drama Manager / Storylets

- E1. Left 4 Dead AI Director（Valve，Michael Booth GDC 2009）：动态控制节奏、怪物生成与资源投放；搜索命中 Drexel 课程存档 "Secrets about LEFT 4 DEAD's AI Director and its Procedural Zombie Population" 与 Shacknews GDC 报道 https://www.shacknews.com/article/57892/left-4-dead-at-gdc 。（搜索摘要级）
- E2. Drama Manager：监控玩家体验并调整戏剧节奏；Drexel 课程讲义 W5-DM-Lecture1（F.E.A.R./Façade 等案例）https://www.cs.drexel.edu/~so367/teaching/2012/CS680/slides/W5-DM-Lecture1.pdf ；Rundale 设计文档 11-drama-manager.md。 （搜索摘要级）
- E3. Storylets / Quality-based narrative（Emily Short 博客标签页 https://emshort.blog/tag/quality-based-narrative/ ）：内容片段按世界状态 quality 可解锁，用可用性条件替代固定线性剧情。 （搜索摘要级）
- E4. Player-Centered AI for Automatic Game Personalization: Open Problems（ACM 2020, DOI 10.1145/3402942.3402951）：讨论根据玩家行为做个性化/节奏适配的开放问题。（搜索摘要级）

## F. 感知系统 / 黑板 / 多智能体协调

- F1. Unreal AI Perception Component：视觉/听觉等配置接入 Behavior Tree 快速入门（见 B3）；Blackboard 作为共享键值状态在 BT 节点间传递数据。（官方文档摘要级）
- F2. 游戏 AI 黑板的经典架构来源：经典 Blackboard 架构（Hayes-Roth 1985）与游戏 AI 的共享黑板：Blackboard 让 Behavior Tree 与 Behavior Tree Service 共享世界状态，但不把规则写死在节点间调用里。（概念级，搜索关联）
- F3. Environment Query System（EQS）以 Score 选择最优位置/对象，送入 Blackboard Key（见 B4）。
- F4. 分层协调（A1）：A-star 寻路、steering behaviors、crowd 处理移动与群体行为，与决策层解耦。

## G. Generative Agents / AI Town / LLM Agent 结合

- G1. Generative Agents: Interactive Simulacra of Human Behavior（Park et al., arXiv:2304.03442）：memory stream → retrieval → reflection → planning 架构；25 个 agent 在 Smallville 小镇中产生社会行为。https://arxiv.org/abs/2304.03442 （论文摘要级）
- G2. AI Town（a16z-infra/ai-town）是 Generative Agents 的开源重实现。https://github.com/a16z-infra/ai-town （仓库级，前项目引用）
- G3. 腾讯云开发者文章《25 个智能体的小镇：记忆流如何长出社会行为》介绍记忆流架构。https://cloud.tencent.com.cn/developer/article/2801581 （搜索摘要级，二手）
- G4. "Procedural Knowledge Improves Agentic LLM Workflows"（AAMAS 2026，DOI 10.65109/VEVZ5917 摘要）：提到把程序性知识/结构化流程供给 LLM 工作流能提升效果（与本仓库 BT 作为流程骨架的主张方向一致）。（搜索摘要级）
- G5. "A Neuro-Symbolic Framework for LLM-Driven Task Planning and Execution"（AI 期刊 2026, DOI 10.3390/ai7100395）：LLM 做任务规划+符号执行/校验的神经符号方向。（搜索摘要级）
