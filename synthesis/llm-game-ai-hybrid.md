---
type: synthesis
topic: "LLM × 传统游戏 AI 的混合架构：慢规划、确定执行、快判断"
entities:
  - "[[entity/behavior-tree]]"
  - "[[entity/goal-oriented-action-planning]]"
  - "[[entity/utility-ai]]"
  - "[[entity/smart-objects]]"
  - "[[entity/ai-director]]"
status: solid
updated: 2026-12-19
---

# LLM × 传统游戏 AI 混合架构

### 核心张力与权衡 (Core Tension & Trade-offs)
- LLM 擅长开放语义、目标拆解与工具调用决策，但不稳定、昂贵、不可逐 tick 调用；传统游戏 AI 擅长确定性快速执行与状态管理，但不懂开放语义。
- 混合点：LLM 只在 plan/replan 阶段输出结构化计划（树 JSON）；每 tick 的执行、重试、中断、回滚由确定性运行时负责；高频打分交给 Utility/Score 类节点。

### 交互动力学分析 (Interaction Dynamics)
- 我们已实测的三层（projects/agent-bt-loop-demo）：LLM planner → compile_tree 校验（白名单/深度/节点数）→ Runtime tick（Status/Sequence/Selector/Retry/Rollback/hot-swap）；运行失败触发 replan 或自动回滚 last_known_good。
- 游戏 AI 原语补齐 Agent 的薄弱面：Running 跨 tick 异步、Selector 每 tick 抢占、Smart Objects 的工具前置条件/效果、Utility 的评分选择、AI Director 的预算/节奏控制。
- 佐证：PORTAL（arXiv:2503.13356）用 LLM 生成行为树 DSL；AAMAS 2026 procedural knowledge 工作流研究；以及我们的 BT 骨架 demo 32 项断言。

### 模式矩阵 / 方案对比 (Matrix & Comparative Analysis)
| 层 | 负责者 | 频率 | 失败处理 |
| --- | --- | --- | --- |
| 慢规划 | LLM | 初始 / 重规划 | 编译校验失败保旧树 |
| 结构执行 | Behavior Tree Runtime | 每 tick | 重试 / Selector 降级 / rollback |
| 快判断 | Utility / Jev 式 Score/Noul/Choice | 每 tick 低频节点 | 确定性回退 |
| 环境契约 | Smart Objects / Tool catalog | 调用时 | 前置条件不满足即失败 |
| 治理 | AI Director / orchestrator | 阶段级 | 预算/重试上限/人工升级 |

### 衍生原子推论 (Derived Conclusions)
- [[conclusion/bt-skeleton-for-agents]]
- [[conclusion/smart-objects-become-tool-protocol]]
