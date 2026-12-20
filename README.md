# YuHang · Traditional Game AI → Modern Agents (OpenLLMWiki)

> 一个基于 Obsidian + OpenLLMWiki 结构的公开知识库：系统梳理**传统游戏 AI** 中那些让 NPC 与世界变生动的思想——Behavior Tree、FSM、GOAP、HTN、Utility AI、Smart Objects、Smart Terrain、Affordance、Perception、Blackboard、EQS、AI Director、Storylets、Needs & Schedules——并把它们映射到**现代 LLM Agent 开发**，附两个可运行项目。

## 核心判断（先给结论）

**余杭的直觉方向成立，但需要精确化**：传统游戏 AI 可迁移的核心不是某个具体算法或引擎实现，而是「**约束下的可信行为工程**」——

1. **行为树 = 确定性执行骨架**：Running 跨 tick 异步、Selector 每 tick 重评估抢占、Retry/Decorator、hot-swap/rollback；LLM 只在 plan/replan 介入（已在项目中跑通，32 项断言 PASS）。
2. **Smart Objects / Smart Terrain / Affordance = Agent 工具协议与环境槽位**：工具/环境声明前置条件、效果、占用与动态可用性，而非只是一份参数表。
3. **Perception + Blackboard + EQS/Utility = 结构化观察、状态外置与打分选路**：避免上下文烂成聊天记录；工具/模型/文件选择可审计。
4. **AI Director / Needs & Schedules / Storylets = 预算与节奏治理、守护任务、按状态解锁技能片段**。

不可整体照搬：帧率耦合实现、把开放语义/创意写死成树、无抢占需求却上 BT、没有失败恢复需求却套回滚。

## 入口导航

| 入口 | 说明 |
|---|---|
| `reports/workbench.html` | **单文件交互式总览**（概念地图 / 能力矩阵 / 混合架构 / 项目链接），浏览器直接打开 |
| `reports/agent-ai-technique-matrix.html` | **技术分配与测试矩阵**（14 项技术 × Agent 封装 × 最小测试；8 题交互选型 + 自定义回答 + 已验证 demo 回放），浏览器直接打开 |
| `reports/benchmark-react-vs-bt.md` | 纯 ReAct vs BT 骨架受控 benchmark（70 次运行：BT 35/35，ReAct 25/35；LLM 调用 40 vs 175） |
| `reports/smart-object-agent-protocol-rfc.md` | Smart Object 工具协议 RFC v0.1（precondition/effect/lease/fencing + 15 项校验） |
| `reports/agent-director-design.md` | Agent Director 设计（预算/节奏/升级治理 + 12/12 演示校验） |
| `reports/deep-research-game-ai-for-agents.md` | Deep Research 长报告（六条线全景、逐项映射、能力矩阵、反模式、开放问题、来源） |
| `entity/` | 14 张概念实体卡（定义 / 机制 / 边界 / 关联） |
| `synthesis/` | 4 篇综合论题（决策范式分层、Smart Objects→工具协议、感知-黑板-导演、LLM × 游戏 AI 混合架构） |
| `conclusion/` | 5 条原子结论（含铁人反方论据、证伪条件、raw 证据反链） |
| `raw/` | 原始证据层（只读）：视频笔记、来源清单、会话证据 |
| `projects/agent-bt-loop-demo/` | 最小可移植 BT 内核 + AgentLoop：数学辅导 / single HTML 小游戏 / 中断回滚 三场景，32 项断言 |
| `projects/behavior-tree-llm-BV18BFKzDETh/` | 前一项目：BV18BFKzDETh 视频 → tier0 skill + 14 页 PPT + 244 秒口播 MP4 + AI 小镇 demo + 评审与验收 |
| `HANDOFF.md` | 当前状态、已完成、待办、下一步入口 |
| `roles/` | 对接角色执行清单（研究者 / 维护者 / Agent 构建者） |

## 已有落地项目的实测结果

- **agent-bt-loop-demo**：`projects/agent-bt-loop-demo/tests/test_demo.py` → TOTAL 32 checks PASSED。
  - 场景 A 数学辅导：查公式瞬时失败 2 次被 Retry 接住 → 计算后端崩溃触发黑板快照+树索引回滚 → 异步计算 Running 跨 tick → 验算 → 答题 20%；LLM 仅调用 1 次。
  - 场景 B single HTML 小游戏：写文件重试 → v1 测试报 missing(score, restart) → 触发 LLM 重规划热替换 v2 → patch → 测试 Running→PASS → 交付 `demos/out/snake.html`；LLM 2 次调用。
  - 场景 C：Selector 抢占 Running 任务并清 scratch；坏计划热替换后崩溃 → 自动回滚 last_known_good 旧树 + 黑板恢复。
- **behavior-tree-llm-BV18BFKzDETh**：`docs/ACCEPTANCE.md` 记录 verify_all 11/11 PASS；技能容量分 10.0（tier0）；3 模型 3 轮评审 R3 一致 HIGH（9.36/9.29/9.20），0 P0/P1；对抗评审问题已修复并复验 HIGH。

## 实测图表（Benchmark 与能力矩阵）

![BT vs ReAct 各场景通过率](reports/figures/benchmark_success_rate.svg)

![35 次运行总消耗：LLM 调用与 token proxy](reports/figures/benchmark_cost.svg)

![能力矩阵：BT 骨架适配度](reports/figures/capability_matrix_fit.svg)

- **受控 benchmark（70 次运行，确定性 Mock LLM；5 次同种子重复，验证确定性，不等同真实统计样本）**：BT 骨架任务通过 **35/35**，纯 ReAct **25/35**；总 LLM 调用 **40 vs 175**（**-77.1%**）；token proxy 21,500 vs 64,500（估算，非实测计费）。差异集中在工具崩溃后的干净状态（BT 5/5 vs ReAct 0/5）与严格 LLM 预算（5/5 vs 0/5）。
- **证据**：[benchmark 报告](reports/benchmark-react-vs-bt.md) · [能力矩阵（含实测校准）](projects/agent-bt-loop-demo/CAPABILITY_MATRIX.md) · [bench/results.json](projects/agent-bt-loop-demo/bench/results.json) · [test_bench.py](projects/agent-bt-loop-demo/tests/test_bench.py) · [bench.py](projects/agent-bt-loop-demo/bench/bench.py)
- **图表生成**：[make_charts.py](projects/agent-bt-loop-demo/bench/make_charts.py)（python projects/agent-bt-loop-demo/bench/make_charts.py）
- **边界**：Mock LLM 非真实模型；token 为假设公式估算；回滚只覆盖内存黑板/树，不撤销外部副作用；不证明 BT 在真实 LLM 语义推理或墙钟延迟上更强。

## 能力矩阵速览

| 场景 | BT 适配度 | 结论 |
|---|---|---|
| 长任务研究/每日简报、代码/HTML 开发 loop、浏览器自动化 | 9/10 | **最适合** |
| 客服/教务多轮流程、旅行/日程规划 | 8–8.5/10 | 适合 |
| 数学辅导 personal agent（多工具+验算+可打断） | 6/10 | 混合偏适合（单次纯问答不适合） |
| 开放研究 / 未知代码库大重构 | 5/10 | 混合（BT 只做外层护栏） |
| Single HTML 一次性小游戏（只问思路）、纯数学证明 | 3/10 | 偏不适合 |
| 创意写作 / 头脑风暴 / 聊天、单次翻译 / 事实问答 | 1/10 | 不适合 |
| 实时游戏 NPC（原片场景） | 10/10 | BT 原生最适合（原片不含 LLM） |

选型 6 问与完整矩阵见 `reports/deep-research-game-ai-for-agents.md` 与 `projects/agent-bt-loop-demo/CAPABILITY_MATRIX.md`。

## 怎么校验 / 贡献

```powershell
# 知识库契约校验（实体/综合/结论 frontmatter、证据反链）
npm run lint

# agent-bt-loop-demo 验收（32 checks）
python projects/agent-bt-loop-demo/tests/test_demo.py

# 前一项目总验收（skill/compile/PPT/demo/工作台；含容量分需 YH_KB_SKILLS）
python projects/behavior-tree-llm-BV18BFKzDETh/tests/verify_all.py
```

新增内容规则见 `AGENTS.md` 与 `schema.md`：结论卡必须带 raw/ 证据反链、falsification_condition 与 strongest_dissent；raw/ 只读不改；搜索摘要不能当作已核验事实，需标注来源级别。

## 目录结构

```text
YuHang-GameAI-to-Agent-OpenLLMWiki/
├── README.md / AGENTS.md / agent.md / schema.md / design.md / HANDOFF.md
├── canonical-terms.json / schema.json / package.json / bin/wiki-lint.mjs
├── raw/          原始证据（视频笔记、检索来源、会话证据）
├── entity/       14 张概念实体卡
├── synthesis/    4 篇综合论题
├── conclusion/   5 条原子结论
├── reports/      Deep Research 报告 + workbench.html
├── projects/     agent-bt-loop-demo + behavior-tree-llm-BV18BFKzDETh
└── roles/        对接角色执行清单
```

## 边界与诚实声明

- 外部来源为 2026-12-17 / 2026-12-19 的搜索引擎摘要 + 少量官方文档/论文页面摘要；未逐页抓取全文，已在 `raw/documents/2026-12-19-traditional-game-ai-sources.md` 标注检索级别。需要更强核验时应补全文抓取与引用页码。
- 能力矩阵来自 3 个 demo + 文献判断 + 首轮 Mock benchmark（7 场景 × 5 次同种子重复，确定性一致；非真实 LLM 统计样本）。下一步扩展到真实 LLM 采样对照（见 benchmark 报告「局限」）。
- `projects/behavior-tree-llm-BV18BFKzDETh` 为控制仓库体积，未提交 10GB 渲染帧目录、分段音频、原片 mp4 与成片 mp4（成片链接说明见 projects/behavior-tree-llm-BV18BFKzDETh/reel/out/README.md）；保留完整 docs、skill、ppt、demo、workbench、tests 与 reel 可复现源（口播稿/时间轴/画布页面）。

## 许可证

MIT License.
