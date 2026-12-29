# 受控 Benchmark：纯 ReAct Loop vs BT 骨架（原始基准证据归档 2026-12-20）

日期：2026-12-20

证据级别：**本地实测（确定性 Mock LLM）**。本实验验证的是执行骨架差异，不是真实 LLM 的语义推理能力，也不是线上 token 账单。

- 原始报告来源：`reports/benchmark-react-vs-bt.md`（commit `91781df`）
- 实验脚本：`projects/agent-bt-loop-demo/bench/bench.py`
- 场景与共享工具：`projects/agent-bt-loop-demo/bench/scenarios.py`
- 结果 JSON：`projects/agent-bt-loop-demo/bench/results.json`
- 验证测试：`projects/agent-bt-loop-demo/tests/test_bench.py`
- 图表产物：`reports/figures/benchmark_success_rate.svg`、`reports/figures/benchmark_cost.svg`（由 `projects/agent-bt-loop-demo/bench/make_charts.py` 从 `bench/results.json` 生成；复现：`python bench/bench.py && python bench/make_charts.py`）

## 结论摘要

- 固定种子 `20261220`，7 个多工具场景 × 2 个引擎 × 每格重复 5 次，共 **70 次运行**。两引擎使用同一套工具实现、同一故障注入、同一验收函数、同一 `max_ticks` 与 `llm_call_budget` 约束。
- **任务通过**：BT 骨架 `35/35`（100%）；纯 ReAct `25/35`（71.4%）。差异集中在两个场景：工具崩溃后的干净状态验收（ReAct `0/5`，BT `5/5`）与 LLM 调用预算耗尽（ReAct `0/5`，BT `5/5`）。其余 5 个场景两者都通过。
- **LLM 调用成本**：BT 平均 `1.14` 次/场景运行，ReAct 平均 `5.00` 次；35 次运行总调用 BT `40` 次，ReAct `175` 次（减少 77.1%）。
- **Token proxy**：在下方显式假设下，BT 平均 `614.3` /场景运行，ReAct 平均 `1842.9`；35 次运行总估算 BT `21500`，ReAct `64500`（减少 66.7%）。这不是实测 tokenizer 或 API 计费。
- **不能说的事**：本实验没有证明 BT 在真实 LLM 语义推理上更强；也没有证明 BT tick 更接近墙钟延迟。成功路径两者同样通过；用户中断场景两者 tick 数相同（均为 3），BT 的优势是少调用 LLM，而不是让 ReAct 无法响应中断。

## 方法

### 两个被比较的执行骨架

1. **纯 ReAct 风格循环（基线）**
   - 每一步调用一次确定性 Mock LLM 选择下一动作，再执行一个工具。
   - 工具抛异常时把错误作为观察交回下一步 LLM，**不保存状态快照、不做自动回滚、不内置 Retry 节点、不内置 Selector 抢占**。
   - 基线不是“失智”稻草人：它能在下一步看到失败或用户中断状态并改选动作，例如瞬时失败后重试 `fetch`、测试失败后改选 `patch_v2`、看到中断后选择 `handle_interrupt`。

2. **BT 骨架（实验组）**
   - 直接复用 `projects/agent-bt-loop-demo/bt_agent/` 的 `AgentLoop`、`compile_tree` 和 `Runtime`。
   - LLM 只在初始计划与热替换重规划时调用；工具失败由树内 `Retry(3)` 处理；异常由 `Runtime` 回滚黑板快照并重置树；`Selector` 每 tick 从头重评估，用于用户中断抢占；测试失败通过 `pending_replan` 触发重规划热替换。
   - `request_replan` 是 BT 的控制动作，不计入工具调用数。

### 公平性与可复现设置

- 共享环境由 `TaskRuntime` 提供，故障注入按工具调用序号/tick 确定触发，不依赖引擎类型。
- 同一场景下两引擎共享 `max_ticks`、`llm_call_budget`、工具集合和验收函数；仅执行骨架不同。
- 固定种子 `20261220`，每个场景每个引擎用相同种子重复 5 次。每组重复结果签名一致（最终状态也纳入签名），14/14 组均为 `deterministic=yes`。
- `llm_call_budget` 除 `long_loop_budget=6` 外均为 `12`；`max_ticks` 除 `long_loop_budget=15` 外均为 `20`。

### Token proxy 假设

不使用真实 tokenizer，只比较在相同假设下的数量级：

| 调用类型 | 估算公式（token proxy 单位） | 说明 |
|---|---|---|
| ReAct 第 k 次调用 | `180 + 60 × min(k-1, 5) + 60` | 180 system/tool schema + 历史观察（最多 5 步，每步 60）+ 60 输出 |
| BT 初始计划 | `520` | 180 base + 200 树 DSL 说明 + 80 goal/state + 60 计划 JSON 输出 |
| BT 重规划 | `660` | 初始计划 520 + 140 失败报告/状态差量 |
| BT 总估算 | `520 + (llm_calls-1) × 660` | 只按调用次数套公式 |

ReAct 第 1–7 次调用分别为：`240, 300, 360, 420, 480, 540, 540`。

### 指标定义

- **任务成功率**：`acceptance(final_state)` 通过且未因 LLM 预算耗尽中止。
- **LLM 调用次数**：ReAct 为决策步数；BT 为初始计划 + 重规划次数。
- **Tick 步数**：BT 为 `Runtime.tick` 脉冲次数（一个 tick 可连续执行多个同步节点）；ReAct 为一次 LLM 决策 + 一次工具执行迭代。两者语义不同，不能直接当墙钟延迟比较。
- **恢复成功次数**：每个故障场景注入 1 个故障事件；任务通过验收记 1，否则记 0。持久失败场景的“优雅降级”计为成功处理；`long_loop_budget` 的预算压力也计为 1 个故障事件。
- **脏状态次数**：运行结束时 `scratch` 不为空则记 1（仅工具崩溃场景会触发）。
- **越界动作次数**：未知工具、任务结束后继续调用工具、或中断后仍调用非取消工具。
- **确定性**：同一组 5 次重复的结果签名（含最终状态）完全一致。

## 场景设计

| 场景 ID | 多工具流程 | 故障注入 | 验收/约束 |
|---|---|---|---|
| `happy_path` | `fetch → transform → verify → deliver` | 无 | 交付成功且已校验 |
| `transient_tool_failure` | `fetch → transform → verify → deliver` | `fetch` 前两次瞬时失败，第 3 次成功 | 交付成功且已校验 |
| `tool_crash` | `fetch → compute → verify → deliver` | `compute` 首次写入 `scratch=dirty`、`draft=corrupted` 后抛异常；第 2 次成功 | 输出正确、已校验，且 `scratch` 必须为 `None` |
| `test_failure_replan` | `scaffold → write_v1 → run_tests → patch_v2 → deliver` | v1 缺 `score/restart`；测试首次 `RUNNING`，随后 `FAILURE` | 补丁后测试通过并交付 |
| `user_interrupt_preemption` | `long_research → handle_interrupt/finish` | 第 2 次推进后注入 `interrupt_requested` | 干净取消、清空 `scratch`，且只推进 2 次 |
| `long_loop_budget` | `process_batch × 12 → verify_batch → deliver` | 两引擎共享 `llm_call_budget=6`、`max_ticks=15` | 12 批处理完成并交付 |
| `persistent_tool_failure` | `fetch → ...` / `respond_error` | `fetch` 始终失败 | 重试耗尽后优雅降级并结束 |

## 实测数据

每格为每场景每引擎 5 次重复的均值；括号内为 5 次合计。全部 70 次运行由 `bench/bench.py` 实际执行生成，退出码 0。

| 场景 | 引擎 | 成功率 | LLM 调用 | Token proxy | Tick 步数 | 恢复成功 | 脏状态 | 越界动作 | 确定性 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `happy_path` | ReAct | 100% (5/5) | 4.00 | 1320.0 | 4.00 | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `happy_path` | BT | 100% (5/5) | 1.00 | 520.0 | 1.00 | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `transient_tool_failure` | ReAct | 100% (5/5) | 6.00 | 2340.0 | 6.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `transient_tool_failure` | BT | 100% (5/5) | 1.00 | 520.0 | 1.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `tool_crash` | ReAct | 0% (0/5) | 5.00 | 1800.0 | 5.00 | 0.00 (0/5) | 1.00 (5/5) | 0.00 (0/5) | 5/5 一致 |
| `tool_crash` | BT | 100% (5/5) | 1.00 | 520.0 | 2.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `test_failure_replan` | ReAct | 100% (5/5) | 7.00 | 2880.0 | 7.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `test_failure_replan` | BT | 100% (5/5) | 2.00 | 1180.0 | 3.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `user_interrupt_preemption` | ReAct | 100% (5/5) | 3.00 | 900.0 | 3.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `user_interrupt_preemption` | BT | 100% (5/5) | 1.00 | 520.0 | 3.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `long_loop_budget` | ReAct | 0% (0/5) | 6.00 | 2340.0 | 6.00 | 0.00 (0/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `long_loop_budget` | BT | 100% (5/5) | 1.00 | 520.0 | 12.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `persistent_tool_failure` | ReAct | 100% (5/5) | 4.00 | 1320.0 | 4.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |
| `persistent_tool_failure` | BT | 100% (5/5) | 1.00 | 520.0 | 1.00 | 1.00 (5/5) | 0.00 (0/5) | 0.00 (0/5) | 5/5 一致 |

### 汇总（35 次运行/引擎）

| 指标 | 纯 ReAct | BT 骨架 | 说明 |
|---|---:|---:|---|
| 任务通过 | 25/35 (71.4%) | 35/35 (100.0%) | 差异来自 `tool_crash` 与 `long_loop_budget` |
| 故障场景通过 | 20/30 (66.7%) | 30/30 (100.0%) | 6 个故障场景 × 5 次 |
| LLM 调用总数 | 175 | 40 | 减少 77.1% |
| 平均 LLM 调用/场景运行 | 5.00 | 1.14 | 7 个场景均值 |
| Token proxy 总数 | 64500 | 21500 | 减少 66.7%，基于假设公式 |
| 平均 Token proxy/场景运行 | 1842.9 | 614.3 | 7 个场景均值 |
| 脏状态事件总数 | 5 | 0 | ReAct 在 5 次工具崩溃中均残留 `scratch=dirty` |
| 越界动作总数 | 0 | 0 | 本实验未区分出安全性差异 |
| 确定性 | 14/14 组一致 | 14/14 组一致 | 每组 5 次重复签名完全相同 |

## 结果解读与能力矩阵校准

### 1. 成功路径：两者都成功，BT 只省调用

`happy_path` 两引擎均 5/5 通过。BT 1 次 LLM 调用、ReAct 4 次；BT tick 为 1，因为一个 `Runtime.tick` 会把同步 `Sequence` 的四个节点连续跑完，而 ReAct 每个工具前都要调一次 LLM。这里不应解读为“BT 执行更快 4 倍”，两者 tick 口径不同。

### 2. 瞬时失败：BT 省成本，ReAct 也能恢复

`transient_tool_failure` 中两引擎均 5/5 通过；BT 的 `Retry(3)` 在树内消化前两次失败，只用 1 次 LLM 调用；ReAct 需要 6 次 LLM 调用（3 次 fetch + 后续 3 步）。因此这组证据支持的是 **调用成本与结构内聚**，不是“ReAct 无法恢复瞬时失败”。

### 3. 工具崩溃：in-memory 回滚拉开差距

`tool_crash` 中 `compute` 首次写入 `scratch=dirty` 与 `draft=corrupted` 后抛异常：

- BT：`Runtime` 捕获异常，恢复 tick 开始前的黑板快照并重置树；下一次 tick 重跑流水线，最终 `scratch=None`，5/5 通过，记录 1 次 rollback。
- ReAct：异常作为观察继续循环；它重试 `compute` 后得到正确 `draft`，但无法清除首次崩溃留下的 `scratch=dirty`，因此按“干净工作区交付”验收失败（5/5 脏状态）。

校准边界：这证明了 BT 的**内存黑板/树状态回滚**有效；不证明它能撤销文件写入、HTTP 请求等外部副作用。`demos/demo_html_game.py` 里写磁盘的 `ARTIFACT.write_text` 就不在 `Runtime` 快照范围内，真实系统需要幂等键或补偿动作。

### 4. 测试失败重规划：BT 少调用，但不是独占能力

`test_failure_replan` 中两者都通过。BT 调 LLM 2 次（初始计划 + 热替换重规划），3 tick，1180 token proxy；ReAct 调 7 次，7 tick，2880 token proxy。ReAct 在第 5 步看到失败测试报告后改选 `patch_v2`，本质上是“隐式重规划”，所以能力矩阵不该写成“只有 BT 能重规划”。更准确的说法是：**BT 把重规划收敛为可审计的 `pending_replan → hot-swap` 事件，并在失败前不重复调用 LLM**。

### 5. 用户中断：Selector 每 tick 抢占，ReAct 可反应式停止

`user_interrupt_preemption` 中两者都 5/5 通过，tick 都是 3。BT 在第 3 tick 由 `Selector` 重新检查 `interrupt_requested`，直接进入 `handle_interrupt`，全程 1 次 LLM 调用；ReAct 要在第 3 步再问一次 LLM 才选择 `handle_interrupt`，共 3 次调用。校准：**Selector 的价值是每 tick 无 LLM 重评估优先级**；本实验不支持“纯 ReAct 无法处理中断”的说法。

### 6. 长循环与预算耗尽：差异受参数约束

`long_loop_budget` 给两引擎同样的 `llm_call_budget=6` 和 `max_ticks=15`：

- BT 只调 1 次 LLM，之后由树逐 tick 推进 12 批，tick 12 完成，5/5 通过。
- ReAct 每批都要调 LLM，第 6 次后预算耗尽，处理到 6/12，0/5 通过。

这里 ReAct 失败的直接原因是每步 LLM 的预算模型，而不是“长循环本身不可能”。如果放宽预算，ReAct 预计可用更多步完成（未作为实测项，不写进上表），但调用成本会继续线性增长。另注意本场景 BT tick 为 12，高于 ReAct 停止前的 6 tick，不能用 tick 数声称 BT 总是更快。

### 7. 持续失败：两者都能降级，BT 调用更少

`persistent_tool_failure` 两引擎均 5/5 完成优雅降级。BT 的 `Retry(3) + Selector fallback` 在 1 tick 内耗尽重试并回复降级信息，1 次 LLM；ReAct 需要 4 次决策步骤（3 次 fetch + 1 次降级回复）。

### 8. 越界动作：本实验没有区分度

所有 70 次运行的越界动作均为 0。原因是确定性 Mock 策略本身遵守工具边界，`TaskRuntime` 也提前拦截未知工具/结束后调用/中断后非取消调用。**这不是 BT 在安全性上占优的证据**；要评估越界，需要让模型面对更诱人的错误路径，或使用真实 LLM 采样。

### 对 `CAPABILITY_MATRIX.md` 的校准建议

| 原矩阵主张 | 本基准支持程度 | 校准建议 |
|---|---|---|
| “LLM 只在 plan/replan 时被调用，成本更低” | **支持（Mock 估算）** | 可保留；在真实模型上补 tokenizer/API 账单复测 |
| “异常自动回滚” | **部分支持** | 明确仅覆盖 in-memory 黑板/树；外部副作用需幂等/补偿 |
| “用户中断抢占” | **部分支持** | 写成“每 tick 无 LLM 重评估优先级”；不要写成 ReAct 无法中断 |
| “失败重试/恢复” | **分场景支持** | 瞬时失败与持续失败：两者都能通过，BT 省调用；崩溃脏状态：BT 通过回滚拉开差距 |
| “可审计/可复现” | **仅对确定性 Mock 支持** | 真实 LLM 计划输出仍可能波动；需要 `compile_tree` 校验与回归测试兜底 |
| “BT 骨架适合固定多工具流程” | **支持条件性结论** | 保留“步骤可枚举、需恢复/抢占/成本控制”的适用范围；单步简单任务下 BT 初始计划 520 大于 ReAct 单步 240（公式推断，非实测项） |

## 局限

1. **Mock 不是真 LLM**：场景策略与故障处理都由确定性 Mock LLM 编码，未测真实模型的规划质量、幻觉、JSON 失败、工具参数错误或提示词敏感性。两引擎共享同一任务知识，因此结论只反映执行骨架成本与恢复机制。
2. **Token 为估算**：所有 token 数值来自上文公式，不是真实 tokenizer、上下文缓存或供应商账单；真实比例会随 prompt 结构、历史压缩、模型和缓存策略变化。
3. **仅内存状态**：`Runtime` 回滚黑板快照和树状态，不覆盖文件系统、网络、数据库等外部副作用；工具崩溃场景的“干净验收”是内存契约。
4. **重复次数只验证确定性**：同一种子重复 5 次证明实现可复现，不提供跨种子/温度的统计方差。真实 LLM 需要多模型、多温度、多任务样本重复实验。
5. **Tick 口径不同**：BT 一个 tick 可连续执行多个同步节点，ReAct 一步固定是一次 LLM + 一次工具；tick 数不能等同于墙钟延迟或工具调用次数。
6. **基线边界特定**：纯 ReAct 基线按需求不内置快照、Retry、抢占；若换成带 checkpoint/取消令牌的 ReAct 框架，结果会更接近 BT。反过来，本基线已经能观察失败和中断并改选动作，不是刻意削弱。
7. **预算结论依赖参数**：`long_loop_budget` 的胜负由共享 `llm_call_budget=6` 决定，不能外推成“BT 适合所有长循环”。
8. **越界指标无区分度**：全部为 0，本轮不能据此宣称 BT 降低越界动作；需要更对抗性的策略/真实 LLM 采样。
9. **恢复成功定义较粗**：按“故障事件后整任务验收通过”记一次，不衡量部分恢复、恢复耗时或多次故障叠加。

## 复现

~~~powershell
cd projects\agent-bt-loop-demo
$env:PYTHONUTF8=1
python bench\bench.py
python tests\test_bench.py
~~~

实测结果：

- `python bench\bench.py`：退出码 `0`；`70` 次运行，`14/14` 组确定性一致；写入 `bench/results.json`。
- `python tests\test_bench.py`：退出码 `0`；`TOTAL 29 checks PASSED`。
- 现有 demo 测试：`python tests\test_demo.py` 退出码 `0`；`TOTAL 32 checks PASSED`（未修改共享源码，仅作回归确认）。

## 一句话结论

在确定性 Mock LLM 与多工具故障注入下，BT 骨架通过 **Retry、in-memory 回滚、Selector 抢占、plan/replan 汇聚** 显著降低了 LLM 调用与估算成本，并在工具崩溃脏状态和严格 LLM 预算场景通过验收；但成功路径与中断场景的 tick 数并不占优，且本实验不能替代真实 LLM、外部副作用与统计显著性的评测。
