# YuHang · Traditional Game AI → Modern Agents (OpenLLMWiki v2.1)

> 一个基于 Obsidian + **OpenLLMWiki v2.1（Dual-Zone Epistemic Debate Ontology）** 架构的公开知识库：系统梳理**传统游戏 AI** 中那些让 NPC 与世界变生动的思想——Behavior Tree、FSM、GOAP、HTN、Utility AI、Smart Objects、Smart Terrain、Affordance、Perception、Blackboard、EQS、AI Director、Storylets、Needs & Schedules——并把它们映射到**现代 LLM Agent 开发**，附两个可运行项目，以及经三席物理隔离对抗辩论法庭（`Counsel != Prosecutor != Judge`）裁决的双区本体图谱与 W3C RDF/SHACL 形式化验证产物。

## 核心判断（先给结论）

**余杭的直觉方向成立，但需要精确化**：传统游戏 AI 可迁移的核心不是某个具体算法或引擎实现，而是「**约束下的可信行为工程**」——

1. **行为树 = 确定性执行骨架（已入 Truth Core `conditional`）**：Running 跨 tick 异步、Selector 每 tick 重评估抢占、Retry/Decorator、hot-swap/rollback；LLM 只在 plan/replan 介入（已在项目中跑通，32 项断言 PASS；严格限定于确定性 Mock 基准下步骤可枚举的多工具故障恢复与预算受限流程）。
2. **Smart Objects / Smart Terrain / Affordance = Agent 工具协议与环境槽位（已入 Auxiliary `agnostic / untested`）**：工具/环境声明前置条件、效果、占用与动态可用性（RFC v0.1 + 15 项协议校验已建，待跨任务真实 LLM 对照实证后晋升）。
3. **Perception + Blackboard + EQS/Utility = 结构化观察、状态外置与打分选路（已入 Truth Core `conditional`）**：外置内存黑板与执行树同步快照回滚可消除工具崩溃后的内存脏状态（独立感知层待进一步实证）。
4. **AI Director / Needs & Schedules / Storylets = 预算与节奏治理、守护任务、按状态解锁技能片段**。

不可整体照搬（已入 Auxiliary `refuted` 死胡同账本）：帧率耦合实现、把开放语义/创意写死成静态 FSM/BT 全盘替代 LLM 循环、无抢占或无失败恢复需求却套用 BT/回滚于单步简单问答。

---

## ⚖️ OpenLLMWiki v2.1 双区认识论与三席法庭真值账本

本库已升级至 **OpenLLMWiki v2.1**，在保持 `raw/` **100% 只读不可变**的前提下，所有 `conclusion/*.md` 均经三席物理隔离法庭（`skills/wiki-debate-tribunal/`，含机械引文门禁 `raw/...#La-Lb` 逐字符核验与单反例一票否决制）裁决，并由零 LLM 双目标本体编译器（`skills/wiki-visualize/`）编译为双区 JSON 图谱、W3C RDF/SHACL 与离线交互视图。

以下统计直接读取自 [`reports/derived/ontology/ontology.json`](reports/derived/ontology/ontology.json) 与 [`debates/traces/trace-manifest.json`](debates/traces/trace-manifest.json)（`0` legacy `solid`，`0` lint errors）：

| 维度 | 精确指标 | 构成明细与核验状态 |
|---|---|---|
| **只读原始证据 (`raw/`)** | **`4` 篇** | `1` 篇 `raw/benchmarks/*.md` + `2` 篇 `raw/documents/*.md` + `1` 篇 `raw/sessions/*.md`（100% 只读不可变，`4/4` 撤回闭包与 SPARQL 等价） |
| **本体图谱节点与边** | **`24` 节点 / `47` 有向类型边** | `14` 张 `entity/` + `4` 篇 `synthesis/` + `6` 条 `conclusion/`；`2` 条信念链（`belief_chains`） |
| **Primary Truth Core (`assertable: true`)** | **`3` 条** | `0` `verified` · **`3` `conditional`**（[`bt-skeleton-for-agents`](conclusion/bt-skeleton-for-agents.md)、[`perception-blackboard-agent-state`](conclusion/perception-blackboard-agent-state.md)、[`selective-transfer-not-wholesale`](conclusion/selective-transfer-not-wholesale.md)）· `0` `guard` |
| **Auxiliary Do-Not-Assert (`do_not_assert: true`)** | **`3` 条** | **`1` `refuted`** 反例卡（[`selective-transfer-not-wholesale--refuted`](conclusion/selective-transfer-not-wholesale--refuted.md)：证伪无差别套用 BT 于单步问答或全盘替代开放式 LLM 循环）+ **`2` `agnostic`** 待测命题（[`agent-believability-under-constraints`](conclusion/agent-believability-under-constraints.md) [`insufficient_evidence`]、[`smart-objects-become-tool-protocol`](conclusion/smart-objects-become-tool-protocol.md) [`untested`]，均附显式 `decisive_test`） |
| **三席法庭判词与会话轨迹** | **`6` 份判词 / `3` 独立会话** | 密封判词 `debates/*.md`（`6` 份）；轨迹归档 [`debates/traces/session-traces.zip`](debates/traces/session-traces.zip)（`103,134` B，`openllmwiki-pro-forum-trace-v1`），Counsel / Prosecutor / Judge 三席宿主模型均为 **`gemini-4-carbon-high`**（`pro`，共 `33` 规划轮次、`130` 条 JSONL 事件、`4,507,719` 总 Tokens） |
| **双目标 `0`-LLM 本体与 RDF/SHACL** | **`407` 三元组 (`PASS`)** | 派生 [`ontology.json`](reports/derived/ontology/ontology.json)、W3C RDF/SHACL [`ontology.ttl`](reports/derived/ontology/rdf/ontology.ttl) + [`shapes.ttl`](reports/derived/ontology/rdf/shapes.ttl)（`SHACL Conforms: true`）与离线交互式本体浏览器 [`reports/derived/ontology/index.html`](reports/derived/ontology/index.html) |

---

## 入口导航

| 入口 | 说明 |
|---|---|
| `reports/derived/ontology/index.html` | **OpenLLMWiki v2.1 离线双区本体浏览器**（Truth Core / Do-Not-Assert 账本 / 依赖爆破半径 / 撤回索引），浏览器直接打开 |
| `reports/workbench.html` | **单文件交互式总览**（概念地图 / 能力矩阵 / 混合架构 / 项目链接），浏览器直接打开 |
| `reports/agent-ai-technique-matrix.html` | **技术分配与测试矩阵**（14 项技术 × Agent 封装 × 最小测试；8 题交互选型 + 自定义回答 + 已验证 demo 回放），浏览器直接打开 |
| `reports/benchmark-react-vs-bt.md` | 纯 ReAct vs BT 骨架受控 benchmark（70 次运行：BT 35/35，ReAct 25/35；LLM 调用 40 vs 175） |
| `reports/smart-object-agent-protocol-rfc.md` | Smart Object 工具协议 RFC v0.1（precondition/effect/lease/fencing + 15 项校验） |
| `reports/agent-director-design.md` | Agent Director 设计（预算/节奏/升级治理 + 12/12 演示校验） |
| `reports/deep-research-game-ai-for-agents.md` | Deep Research 长报告（六条线全景、逐项映射、能力矩阵、反模式、开放问题、来源） |
| `entity/` | 14 张概念实体卡（定义 / 机制 / 边界 / 关联） |
| `synthesis/` | 4 篇综合论题（决策范式分层、Smart Objects→工具协议、感知-黑板-导演、LLM × 游戏 AI 混合架构） |
| `conclusion/` | 6 条 v2.1 双区裁决结论（3 条 Truth Core `conditional` + 3 条 Auxiliary `do_not_assert`：`1` `refuted` + `2` `agnostic`） |
| `debates/` | 6 份三席对抗法庭密封判词 + `debates/traces/` 物理隔离会话轨迹包（`session-traces.zip` + `trace-manifest.json`） |
| `raw/` | 原始证据层（4 篇，100% 只读不可变）：基准原始记录、视频笔记、来源清单、会话证据 |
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
- **图表生成**：[make_charts.py](projects/agent-bt-loop-demo/bench/make_charts.py)（`python projects/agent-bt-loop-demo/bench/make_charts.py`）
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

## 怎么校验 / 贡献（OpenLLMWiki v2.1 CLI Quickstart）

```bash
# 1. OpenLLMWiki v2.1 strict-v2 双区契约、证据反链与片段哈希校验
node bin/wiki-lint.mjs --root .

# 2. 检查 0-LLM 双目标本体派生产物是否最新
node skills/wiki-visualize/scripts/generate-ontology.mjs --root . --check

# 3. 查询双区本体状态（Truth Core + Auxiliary）与禁止断言账本 (do_not_assert)
node bin/query-ontology.mjs --root . ask ""
node bin/query-ontology.mjs --root . auxiliary

# 4. 0-LLM 确定性计算 raw 证据撤回时的受影响结论闭包
node bin/query-ontology.mjs --root . withdraw raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md

# 5. W3C RDF / SHACL (407 triples) 形状校验与 SPARQL 100% 集合等价核验
node bin/query-ontology.mjs --root . verify-rdf

# 6. 校验三席对抗辩论判词与会话轨迹归档 (session-traces.zip + trace-manifest.json)
node skills/wiki-debate-tribunal/scripts/verify-debate.mjs --audit-repo --root .
python skills/wiki-debate-tribunal/scripts/archive-debate-traces.py --verify --root .

# 7. 运行 v2.1 本体与法庭单元测试 (22/22) 及两个落地项目回归测试
node --test tests/*.test.mjs
python projects/agent-bt-loop-demo/tests/test_demo.py
python projects/behavior-tree-llm-BV18BFKzDETh/tests/verify_all.py
```

新增内容规则见 `AGENTS.md`、`schema.md` 与 `skills/wiki-debate-tribunal/SKILL.md`：所有结论卡必须锚定 `raw/...#La-Lb` 逐行证据反链、显式 `scope_boundary`、`falsification_condition` 与 `strongest_dissent`，并经三席法庭裁决后入库；`raw/` 只读不可修改；搜索摘要不能当作已核验事实，需标注来源级别。

## 目录结构

```text
YuHang-GameAI-to-Agent-OpenLLMWiki/
├── README.md / AGENTS.md / agent.md / schema.md / design.md / HANDOFF.md
├── canonical-terms.json / schema.json / ontology-schema.json / package.json
├── bin/          wiki-lint.mjs + query-ontology.mjs + wiki-lint.ps1
├── raw/          原始证据（4 篇，100% 只读：基准记录、视频笔记、检索来源、会话证据）
├── entity/       14 张概念实体卡
├── synthesis/    4 篇综合论题
├── conclusion/   6 条 v2.1 双区裁决结论（3 Truth Core + 1 Refuted + 2 Agnostic）
├── debates/      6 份三席法庭密封判词 + traces/{session-traces.zip,trace-manifest.json}
├── skills/       wiki-debate-tribunal（三席法庭）+ wiki-visualize（0-LLM 本体编译器）
├── tests/        ontology-v2.test.mjs（22 项 v2.1 本体与法庭单元测试）
├── reports/      Deep Research 报告 + workbench.html + derived/ontology/（JSON/RDF/SHACL/HTML）
├── projects/     agent-bt-loop-demo + behavior-tree-llm-BV18BFKzDETh
└── roles/        对接角色执行清单
```

## 边界与诚实声明

- 外部来源为 2026-12-17 / 2026-12-19 的搜索引擎摘要 + 少量官方文档/论文页面摘要；未逐页抓取全文，已在 `raw/documents/2026-12-19-traditional-game-ai-sources.md` 标注检索级别。需要更强核验时应补全文抓取与引用页码。
- 能力矩阵来自 3 个 demo + 文献判断 + 首轮 Mock benchmark（7 场景 × 5 次同种子重复，确定性一致；非真实 LLM 统计样本）。下一步扩展到真实 LLM 采样对照（见 benchmark 报告「局限」及 `Auxiliary Do-Not-Assert` 账本中的 `decisive_test`）。
- `projects/behavior-tree-llm-BV18BFKzDETh` 为控制仓库体积，未提交 10GB 渲染帧目录、分段音频、原片 mp4 与成片 mp4（成片链接说明见 `projects/behavior-tree-llm-BV18BFKzDETh/reel/out/README.md`）；保留完整 docs、skill、ppt、demo、workbench、tests 与 reel 可复现源（口播稿/时间轴/画布页面）。

## 许可证

MIT License.
