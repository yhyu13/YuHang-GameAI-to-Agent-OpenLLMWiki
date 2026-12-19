---
type: conclusion
claim: "Smart Objects 的工程映射是带前置条件与状态约束的 Agent 工具协议"
status: solid
confidence: high-inference
evidence_sources:
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L34-L38]]"
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L49-L52]]"
  - "[[raw/sessions/2026-12-19-game-ai-to-agent-session.md#L24-L28]]"
related_entities:
  - "[[entity/smart-objects]]"
  - "[[entity/smart-terrain]]"
  - "[[entity/affordance]]"
  - "[[entity/environment-query-system]]"
falsification_condition: "若将所有工具/环境交互都硬编码进 Agent 提示词或角色逻辑后，在新增工具、权限变化与并发占用场景下仍无维护成本和调用错误，则此结论失效。"
strongest_dissent: "现有 MCP/工具描述/JSON schema 已经提供了足够声明；Smart Objects 只是游戏模拟对象的概念，把它升级成带前置条件/效果/租约的完整协议可能是过度设计，很多团队只需要 name+description+参数表。"
updated: 2026-12-19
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
