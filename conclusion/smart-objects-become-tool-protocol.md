---
type: conclusion
claim: "将游戏 AI 的 Smart Objects 映射为带前置条件、状态效果与占用租约的动态 Agent 工具协议（待对照实证）"
status: agnostic
confidence: hypothesis
scope_boundary: "当前 raw/ 仅包含传统游戏与模拟领域的二级搜索摘要线索（The Sims INRIA 讲义、Simon smart objects/smart terrain、SEAL 环境标注、Gibson affordance、UE Blackboard+Perception+EQS 摘要及 simgrammar 仓库存在 smart-objects.yaml 文件，且文献清单明确标注未逐页抓取全文）。本地 Agent 代码与 70 次受控基准仅实现了静态 compile_tree 工具名白名单校验与 TaskRuntime 静态边界拦截（未知工具/结束后调用/中断后非取消调用），从未构建“声明前置条件、状态效果与并发占用租约并按状态动态暴露可用集合”的工具注册表原型，且 70 次基准运行中两引擎越界动作均为 0 vs 0（无安全性区分度），亦无任何对比标准 MCP / OpenAPI JSON Schema 的实证数据，依法归入 agnostic。"
evidence_sources:
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L3-L3]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L34-L38]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52]]"
  - "[[raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L153-L155]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L17]]"
evidence_hashes:
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L3-L3:6791cc5d1b773dcb6a60575eff60508a6119409a92726197bde5f8c2634ffa08"
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L34-L38:a27a8ba27f259289ad4f9597e7c2b5e798aa3e18c2d32cd99ca638f1a5b100e6"
  - "raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52:4eb8f7eacba408ca1cd2a28d3abe3e01aae4448a812913af9581b53d0cc2040b"
  - "raw/benchmarks/2026-12-20-react-vs-bt-benchmarks.md#L153-L155:c48717cb42f40c4c0f07e7b7f7ff51ee8327987991e8efc4a4c6b1de2ccee98a"
  - "raw/sessions/2026-12-19-game-ai-to-agent-session.md#L17-L17:375241062d3dd0239001b1fd6fb34532a211a0869f73c3a5b573b8a42966c01e"
related_entities:
  - "[[entity/smart-objects]]"
  - "[[entity/smart-terrain]]"
  - "[[entity/affordance]]"
  - "[[entity/environment-query-system]]"
falsification_condition: "在包含动态权限变更、运行时工具增删与多 Agent 并发资源争用的真实 LLM 工具调用受控实验中，若完整声明前置条件、状态转移效果与占用租约的动态 Smart-Object 工具协议相比“标准 MCP / OpenAPI JSON Schema（name + description + 参数类型约束）+ 静态白名单校验”在越权/脏状态冲突率、计划一次合法率及协议维护成本上无统计显著净优势，则该工程映射主张被证伪。"
strongest_dissent: "现有工业界标准工具协议（MCP、OpenAPI JSON Schema）配合服务端幂等鉴权与静态白名单已足以覆盖绝大多数单/多 Agent 工具调用契约；将游戏模拟中面向空间槽位动画交互的 Smart Objects 升级为带完整 STRIPS 式前置条件/状态效果与并发租约的通用工具注册协议，不仅在真实开放 API 上难以精确定义完整状态效果，还会显著加重工具接入负担。"
agnostic_reason: untested
decisive_test: "构建带前置条件、状态转移效果与并发占用租约的动态 Smart-Object 工具注册表原型，在含动态权限切换、诱人错误路径与多 Agent 并发锁冲突的真实 LLM 对抗采样基准上，与标准 MCP/OpenAPI JSON Schema + 静态白名单基线对比越界冲突率、计划合法率与 schema 维护成本。"
debate_ref: "debates/smart-objects-become-tool-protocol.md"
updated: 2026-12-29
---


# Smart Objects 的工程映射是 Agent 工具协议

### 核心主张声明 (Claim Statement)
游戏 AI 的 smart objects（物件自带交互槽位/前置条件/效果）映射到 Agent 的工具目录与动态环境注册表：工具/环境对象应声明前置条件、状态变化与占用约束，按状态动态暴露可用集合。

### 论证链条 (Chain of Reasoning)
1. **经验现象 (Observation)**：The Sims 的 smart objects 让角色按需求交互而不为每件家具写死角色逻辑；UE 侧以 Blackboard + AIPerception + EQS 把环境发现与评分从行为树中拆出；SimGrammar 等现代模拟项目把 smart-objects 显式列成机制模块。
2. **机制演绎 (Deduction)**：LLM 生成计划的合法性取决于工具契约是否完整；仅靠 name+参数会在前置条件不满足/并发占用/状态冲突时失败，而带 precondition/effect/占用状态的注册表使校验器与评分器能提前拒绝或改选。
3. **备选解释排除 (Alternative Rejection)**：把失败归因于 LLM 笨并不能解释"同一工具在权限/锁/资源变化后失效"的确定性问题；需要环境侧的声明与校验。

### 证伪条件与失效边界 (Falsification Boundary)
单用户、单工具、无状态、无并发的一次性调用不需要完整协议；工具数量极少时一个普通函数即可，无需 smart object 化。

### 铁人反方论据 (Steel-man Counter-Argument)
成熟协议（MCP、OpenAPI）与现成 schema 校验可能足够，额外抽象（affordance 评分、占用租约）可在真正多人/并发/长期任务出现后再引入；早期抽象会拖慢原型。

### 采纳代价与代偿 (Cost & Trade-offs)
工具目录需维护 description、参数类型与范围、前置条件/效果、占用语义；换来的是编译器/校验器可拦截越权与脏状态、工具可复用、环境变化可动态反映到可用集合。

### 三席辩论裁决摘要 (Pro-Forum Tribunal Verdict)
- **裁决状态**: `agnostic` (`epistemic_zone: auxiliary`, `confidence: hypothesis`)
- **适用边界 (scope_boundary`)**: 当前 raw/ 仅包含传统游戏与模拟领域的二级搜索摘要线索（The Sims INRIA 讲义、Simon smart objects/smart terrain、SEAL 环境标注、Gibson affordance、UE Blackboard+Perception+EQS 摘要及 simgrammar 仓库存在 smart-objects.yaml 文件，且文献清单明确标注未逐页抓取全文）。本地 Agent 代码与 70 次受控基准仅实现了静态 compile_tree 工具名白名单校验与 TaskRuntime 静态边界拦截（未知工具/结束后调用/中断后非取消调用），从未构建“声明前置条件、状态效果与并发占用租约并按状态动态暴露可用集合”的工具注册表原型，且 70 次基准运行中两引擎越界动作均为 0 vs 0（无安全性区分度），亦无任何对比标准 MCP / OpenAPI JSON Schema 的实证数据，依法归入 agnostic。
- **辩论回执**: [[debates/smart-objects-become-tool-protocol.md]]
- **待决原因**: `untested` — **决定性实验**: 构建带前置条件、状态转移效果与并发占用租约的动态 Smart-Object 工具注册表原型，在含动态权限切换、诱人错误路径与多 Agent 并发锁冲突的真实 LLM 对抗采样基准上，与标准 MCP/OpenAPI JSON Schema + 静态白名单基线对比越界冲突率、计划合法率与 schema 维护成本。
- **裁决理由**: 依据司法四律裁定：(1) 按第一律剔除原卡跨卡错配引用 raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28（IND-01：该段纯属 BT 骨架任务适用性矩阵，全文未出现 Smart Objects、affordance、前置条件、占用租约或工具协议），保留游戏侧 Smart Objects 与 UE EQS/Blackboard 基础概念文献来源（traditional-game-ai-sources.md#L34-L38、#L49-L52）并补入检索核验级别说明（#L3-L3）及本地静态白名单与零区分度越界基准记录（session.md#L17-L17、benchmarks.md#L153-L155）；(2) 按第二律与第三律，检察官三项致命指控（IND-01 错配引用、IND-02 遗漏本地仅用静态白名单且 70 次运行越界动作 0 vs 0 无区分度的事实、IND-03 将未抓全文的游戏模拟概念搜索摘要膨胀为已验证的 Agent 动态工具协议规范）全部成立；由于该协议映射在 raw/ 中完全未经原型实现与对照实验检验（untested），不得进入 Truth Core，裁定为 agnostic（hypothesis），并废除原卡针对“硬编码提示词且要求零错误零维护成本”的稻草人循环证伪条件，改绑对比标准 MCP/OpenAPI JSON Schema 的可证伪实验契约。
