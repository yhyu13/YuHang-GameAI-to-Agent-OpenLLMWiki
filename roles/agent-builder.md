# Agent 构建者执行清单

- 目标：把本库的概念落到真实 agent loop 时，先选型再实现。
- 步骤：
  1. 用 6 问选型：步骤可枚举？跨 tick 异步？失败恢复？中断抢占？审计/控成本？多流程复用？→ 决定 BT 骨架 / 混合 / 直接 LLM。
  2. 参考 `projects/agent-bt-loop-demo/bt_agent/` 移植内核：Status / Blackboard / Selector（每 tick 重评估）/ Sequence（记住 Running 索引）/ Retry / Runtime 异常回滚（黑板快照 + reset 树）/ hot_swap。
  3. 工具按 Smart Object 思路声明 precondition/effect/占用；LLM 只在 plan/replan 产出计划 JSON，先校验后挂载。
  4. 写失败注入测试（工具瞬时失败、异常崩溃、测试失败触发 replan、中断抢占、坏计划回滚）。
- 红线：不要在每 tick 调 LLM；不要把开放推理写死成树；不要用裸 http 发 API Key。
