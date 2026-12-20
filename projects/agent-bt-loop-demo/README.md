# Behavior Tree × Agent Loop — 最小可套用骨架 Demo

把行为树骨架从游戏 NPC 抽出来，套进真实 agent loop 的最小可运行 demo：**多工具 + 异步 Running + 失败重试 + 测试失败触发 LLM 重规划热替换 + 用户中断抢占 + 异常自动回滚**。

零第三方依赖（纯 Python 3.13 标准库），可直接把 `bt_agent/` 两个文件拷进你的 agent 项目，或把 `planner.plan()` 换成真实 LLM 调用。

## 一键运行

```powershell
cd agent-bt-loop-demo
$env:PYTHONUTF8=1
python run_demo.py          # 跑三个场景并生成 out/trace-report.html
python tests\test_demo.py   # 32 项断言，期望 TOTAL 32 checks PASSED
```

产出：
- `out/trace-report.html`：单文件可视化轨迹报告（事件表 + 统计）
- `demos/out/snake.html`：场景 B 真正写出的 single HTML 小游戏（含 canvas、分数 #score、重新开始按钮）

## 三个场景（跑通的证据）

| 场景 | 任务 | 用到的 BT 能力 | 实测结果 |
|---|---|---|---|
| A 数学辅导 personal agent | 回答"长 12 宽 7，长增加 20% 后面积增加百分之几？" | Sequence + Retry(3) + Running 跨 tick + 异常回滚 | 工具查公式瞬时失败 2 次→第 3 次成功；计算后端崩溃→rollback（黑板恢复+序列重置）；异步计算 Running→SUCCESS；验算通过→作答 20%；LLM 只调用 1 次 |
| B single HTML 小游戏 loop | "用 single HTML 做贪吃蛇，要有分数显示和重新开始按钮" | Selector 优先级 + Retry + Running + 重规划 hot-swap | v1 测试报 missing(score, restart)→触发 replan→LLM 输出 v2 计划热替换→patch→测试 Running→PASS→交付；LLM 调用 2 次、热替换 1 次 |
| C 中断抢占 + 坏计划回滚 | 长任务中途用户喊停；坏计划上线后工具崩溃 | Selector 每 tick 重评估抢占 + last_known_good rollback + 黑板快照 | 第 3 tick 被 interrupt 分支抢占，长任务取消且 scratch 清空；坏计划崩溃→自动回滚旧树、黑板恢复、旧树下一 tick 正常收尾 |

## 架构

```text
Goal ──► Planner (LLM, 只在 plan/replan 调用)
            │  输出 plan JSON（行为树 DSL）
            ▼
        compile_tree()  ── 白名单校验：type/action/condition、深度≤10、节点≤60
            │
            ▼
      Runtime (tick 脉冲)                    Blackboard（共享状态/审计）
        ├─ Status: SUCCESS │ FAILURE │ RUNNING
        ├─ Sequence（记住 Running 子节点索引，Failure 重置）
        ├─ Selector（每 tick 从头重评估 → 天然支持高优先级抢占）
        ├─ Retry / Inverter / Condition / Action
        ├─ tick 异常 → 恢复黑板快照 + 回滚 last_known_good + reset 树索引
        └─ hot_swap(new_root)（重规划成功才替换，失败保留旧树）
            │
            ▼
       AgentLoop.run(): tick 循环；处理 pending replan；直到 finished 或 max_ticks
```

## 文件结构

```text
agent-bt-loop-demo/
├── bt_agent/
│   ├── bt_core.py        # Status / Blackboard / Node / Sequence / Selector / Retry / Inverter / RepeatForever / Runtime
│   └── agent.py          # compile_tree 校验编译器 / AgentLoop / RunReport / tree_spec_validate
├── demos/
│   ├── demo_math_tutor.py           # 场景 A
│   ├── demo_html_game.py            # 场景 B
│   ├── demo_interrupt_rollback.py   # 场景 C
│   └── out/snake.html               # 场景 B 的真实交付物
├── tests/test_demo.py    # 32 项断言（含未知节点/动作/超深树拒绝等负向用例）
├── run_demo.py           # 一键运行 + 生成 out/trace-report.html
├── CAPABILITY_MATRIX.md  # 能力矩阵：什么问题适合 / 不适合
├── out/trace-report.html # 轨迹报告
└── README.md
```

## 接入真实 LLM（替换 MockPlanner）

Planner 只有一个接口：

```python
plan(goal: str, state: dict, reason: str) -> dict  # 返回 plan JSON
```

- 把 system prompt 写成："输出一棵行为树 JSON，节点 type ∈ {sequence, selector, inverter, retry, condition, action}，只能引用以下 tools/conditions：<注册表>"，并要求只输出 JSON。
- 返回后先跑 `tree_spec_validate(spec)` 与 `compile_tree(spec, actions, conditions)`；抛 `BuildError` 时保留旧树（可让 LLM 带错误信息自动修复 1 次）。
- 只有 **initial / replan** 才调用 LLM；每个 tick 只跑确定性工具，成本可控。
- 真实场景里把同步工具返回 `SUCCESS/FAILURE`，把异步作业（job id 未完成）返回 `RUNNING`，下一 tick 查询结果。

## 设计要点（从评审踩坑里带出来的）

1. **异常回滚必须同时恢复黑板 + 重置树索引**：只恢复黑板不重置 Sequence 索引会跳过已被回滚的步骤（`demo_math_tutor` 里 tick 1 崩溃→tick 2 重新从 lookup 开始）。
2. **hot_swap 之前先编译/校验，失败保旧树**：坏计划崩溃时 Runtime 自动回滚到 last_known_good。
3. **Selector 每 tick 从第 0 个子节点重评估**：高优先级分支（用户中断/安全事件）才能抢占正在 Running 的低优先级任务。
4. **黑板上不放会被回滚污染的运行态到树节点里**：Running 的异步作业状态可以放黑板或 Action 闭包中；本 demo 演示了两类。
5. **所有事件进 trace/events**：重试、测试失败、重规划、回滚都能审计与断言。

## 扩展实验与治理（2026-12-20）

- 受控 benchmark（ReAct vs BT）：bench/bench.py + bench/results.json + tests/test_bench.py（29 checks PASS）。结果与图表见 ../../reports/benchmark-react-vs-bt.md。
- Smart Object 工具协议 RFC v0.1：../../reports/smart-object-agent-protocol-rfc.md + protocol/protocol_check.py（15 checks PASS）。
- Agent Director 设计：../../reports/agent-director-design.md + director/director_demo.py（12/12 PASS）；已实现真实集成适配器 director/agent_director_adapter.py（DirectedAgentLoop 包装真实 bt_agent.AgentLoop/Runtime）+ tests/test_director_adapter.py（20 checks PASS：health path 0 directives；stubborn blocker -> reflect -> switch_strategy -> 真实 replan -> pause_escalate；确定性一致）。
- 图表生成：bench/make_charts.py -> ../../reports/figures/*.svg。

## 能力矩阵摘要

详细见 `CAPABILITY_MATRIX.md`：
- **最适合**：长任务研究/简报、代码循环、浏览器自动化、客服/教务多轮流程、实时游戏 NPC。
- **混合**：数学辅导/家长助手（多工具+验算+可打断时有增益；单次纯问答别上 BT）、开放研究（BT 只做外层护栏）。
- **不适合**：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程（用工作流引擎）。

## 边界

- 本 demo 的 Planner 是确定性规则的 `MockPlanner`，用于证明骨架和失败恢复路径；不包含真实 LLM 调用或真实浏览器测试。
- `snake.html` 是场景 B 的工具产物，已含游戏脚本；未做逐帧玩法回归。
- BT 不替代开放推理：它管"怎么稳定执行/恢复/中断"，LLM 管"做什么/怎么想"。
