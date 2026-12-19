# YuHang-OpenLLMWiki 落地探查报告（第一分册）：知识库、学习与 Agent 架构类工程

> **执行探查角色**：Orca Worker explorer (`repo_scout_1`, id: `eeqik9kklw8ufw2d84re9zfd`)  
> **审阅与整合**：Lead Agent  
> **探查日期**：2026-12-11  

---

## 一、 探查成果与关键项目拓扑

本次探查覆盖了本机 `C:/Git-repo-AI/` 下的 6 个关键知识、学习与 Agent 架构工程：
1. **11_KnowledgeBase/yuhang_prompt**：系统提示词的科学迭代法（用例驱动判分，v1: 25/45 -> v3.1: 43/45）。
2. **AI_KnowledgeBase/AI_And_Game**：生产级 AI 与游戏行业情报日更 Cron Pipeline（强制包含一句话可证伪论题与量化指标）。
3. **AIAgentLearning**：具备 Obsidian 原生配置，沉淀了系统的 Agent 技术全景（ReAct/Reflexion/MCP）与 FDE 现场部署方法论。
4. **AI_Tutor-LearnerTown**：Three.js + 声明式蓝图的 3D AI 教育交互世界，拥有 26 个工程 SPEC 与 22 个严重 Bug 调试台账。
5. **Kimi_Agent_ProtocolOS 读书闭环**：Andrew Huberman 生理协议库（818KB 原始文本）与 WorkBuddy SQLite/jsonl 会话自动导出流水线。
6. **CS2680-Courseware**：哈佛 2026 秋季《现代 AI 系统优化与 Agent 架构》权威教材镜像与 8 份 Slides 文本。

---

## 二、 数据映射到 raw/ (sessions & documents) 落地蓝图

- **raw/documents/**：
  - `prompt-engineering/`：提示词迭代法长文与 v1~v3.1 版本对比矩阵；
  - `industry-intelligence/`：日更 AI & 游戏前沿报告与可点击源证据；
  - `fde-methodology/`：FDE 现场本体三步法与双人战术手记；
  - `learner-town-specs/`：26 个工程 SPEC 与 `07-JOURNEY.md` 的 22 个踩坑台账；
  - `health-protocols/`：Huberman 睡眠/多巴胺协议原文；
  - `cs2680-academic-archive/`：哈佛 CS2680 课件全文、Digest 摘要与评测基准笔记。
- **raw/sessions/**：
  - `prompt-benchmarks/`：从 `raw.jsonl` 转录的 206KB 真实模型测试会话；
  - `workbuddy-interactions/`：通过 SQLite/jsonl 导出的真实 Agent 交互转录流；
  - `project-evaluations/`：根据 Bug 台账重构的真实排错上下文。

---

## 三、 提炼的 8 大核心 Entity 概念

1. `entity/agent-harness-loop.md` (架构)：Agent 外壳与循环控制流（ReAct/Reflexion），决定落地工程下限。
2. `entity/model-context-protocol.md` (模式)：标准化上下文与工具暴露协议，终结 N×M 胶水代码。
3. `entity/prompt-regression-testing.md` (模式)：用例化与自动化判分，坚决反对直觉修改。
4. `entity/forward-deployed-engineer.md` (概念)：嵌入一线的复合工程角色，负责本体锁定与最后一公里交付。
5. `entity/agent-friendly-rendering.md` (架构)：优先选择纯文本、声明式且支持快照校验的渲染栈（Vanilla Three.js）。
6. `entity/falsifiable-market-thesis.md` (模式)：具备量化反证阈值与明确失效条件的行业结构化论题。
7. `entity/circadian-dopamine-loop.md` (概念)：基于晨间光照与神经递质调控的生物钟协议。
8. `entity/runtime-budget-gate.md` (模式)：防止级联超时的快速失败（Fast-fail）门控机制。

---

## 四、 提炼的 2 大系统张力 Synthesis 专题网络

### 1. `synthesis/agent-systems-engineering-tradeoffs.md`
- **主题**：Agent 系统级架构的性能、可靠性与上下文经济学
- **关联实体**：agent-harness-loop, model-context-protocol, context-rot, prompt-regression-testing, runtime-budget-gate (5 实体)
- **核心张力**：动态工具扩展性 vs 上下文膨胀注意力衰减（Context Rot）；长思考（Thinking Token）精度 vs 客户端 SLA 延迟预算。

### 2. `synthesis/ai-native-product-last-mile.md`
- **主题**：生成式 AI 产品落地最后一公里：从技术原型到客户价值交付
- **关联实体**：forward-deployed-engineer, agent-friendly-rendering, falsifiable-market-thesis, runtime-budget-gate (4 实体)
- **核心张力**：全自动化生成幻想 vs 确定性装配底线；客户混乱非标数据 vs 模型对结构化 Ontology 的依赖。

---

## 五、 时间序列前向回测 (Walk-Forward Backtesting) 验证点

- **2022-2023 -> 2024 (Agent 架构)**：LangChain 线性链式调用长流程雪崩，回测验证状态机（LangGraph）与协议化工具（MCP）的必然性。
- **2024 -> 2025-2026 (代码 Agent)**：长上下文出现大海捞针衰减，回测验证 Claude Code / SWE-bench 依靠原生 Harness 与工具工程制胜。
- **提示词实验 (yuhang_prompt)**：回测揭示提示词字数与依从性呈倒 U 型曲线，过长规则（59行）反致注意力分散（通过率跌至 33/44），精简至 40 行达 43/45，将“冗余规则为负资产”写回知识库。
- **虚拟世界构建 (LearnerTown)**：回测揭示文本直接生成 3D Mesh 面数失控且无拓扑，工业界必然退回“LLM 蓝图 + 人工模块资产库 PCG 装配”。

---

## 六、 2027 年前瞻工业落地方案推演

1. **`conclusion/2027-agent-native-operating-system.md`**：通用操作系统原生集成 MCP 与进程级沙箱，传统命令行与 GUI 退化为 Agent 结构化通信中间件（证伪条件：端侧推理成本未降 70% 或 OS 厂商因安全全面封杀）。
2. **`conclusion/2027-procedural-world-assembly-compiler.md`**：交互式 3D 学习世界全面转向端侧轻量语义蓝图实时编译为 WebGPU/Gaussian Splatting，彻底抛弃传统重型引擎管线。
