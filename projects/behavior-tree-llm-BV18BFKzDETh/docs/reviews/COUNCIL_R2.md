# Council 第 2 轮独立评审（修复后复审）

日期：2026-12-18
对象：`skill/game-ai-behavior-tree-llm/` v1.0.0（R1 → 修复后：selftest 137/137，容量分 10.0，新增 compile_tree.py）
方式：3 个独立 subagent、不同模型；要求逐条复测 R1 的 8 组 P1 并自由找剩余缺陷。

| 评审员 | 模型 | 结论 | 分数 | 契约 | 可执行 | 抗错 | 恢复 | 边界 | 诚实 | 维护 |
|---|---|---|---|---|---|---|---|---|---|---|
| R2-Reviewer-LunaOpenAI | openai/gpt-6-luna | MEDIUM | 8.33 | 8.50 | 9.20 | 8.00 | 6.00 | 8.40 | 9.00 | 8.00 |
| R2-Reviewer-Inherit | 继承 Lead 模型 | HIGH | 8.82 | 8.70 | 9.20 | 8.80 | 8.80 | 9.00 | 8.30 | 8.80 |
| R2-Reviewer-Luna56 | gpt-5.6-luna | LOW | 8.12 | 8.80 | 9.50 | 7.00 | 6.50 | 7.20 | 8.80 | 8.00 |

## R1 八组 P1 复测（三位一致确认已修）
1. CLI/load/hot_swap 强制 validate_tree、构建期 provider 预检，非法树保旧树 — 已修
2. hot_swap/rollback 清理 `_` 瞬态键；抢占/retreat/失败清 `_attack_pending` — 已修
3. 响应式 Selector 在攻击 Running 中 hp=1 下一 tick 抢占转撤退并治疗 — 已修
4. 参数 min/max；NaN/Infinity/10**400 拒绝；末尾换行 fullmatch 拒绝 — 已修
5. store_as 保留核心键与 `_` 拒绝；initial_state 核心类型校验 — 已修（但构造器覆盖仍可绕过，见下）
6. example_tree 与 prompt-to-tree：target=null 不攻击；hp=15 撤退→治疗不循环 — 已修
7. tick 异常捕获并回滚 last_known_good；compile_tree.py 可运行 — 部分修（黑板副作用未还原，见下）
8. ghost_noul 等 catalog/runtime 不一致在构建期拒绝 — 已修

## 剩余 P1（三家共同指向，进入最终修复）
1. **构造器 `initial_state` 覆盖绕过校验**（`scripts/bt_runtime.py:703-705, 723-725`）：传 `{"hp":"oops"}`、`NaN`、`{"_attack_pending":1}` 能进入黑板。
2. **`rollback_to(tree_doc)` 未校验**（`scripts/bt_runtime.py:816-821`）：可载入 `store_as="hp"` 的非法树。
3. **tick 异常回滚未恢复黑板**（`scripts/bt_runtime.py:733-749`）：动作写 hp=7 后抛错，树回滚且报 `rolled_back=true`，但黑板仍是脏 hp=7。

## P2
- history 无上限（1000 tick 留 1000 条 / 6016 trace 节点）。
- compile_tree.py：`initial_state` 布尔修复用 `bool("false")` 变 True；`threshold:"0.5"` 字符串未转数值；"不要攻击"未参与否定判断。
- examples/prompt-to-tree.md 文档写阈值 30，例 2 实际为 25。

→ 3 项 P1 修复后进入第 3 轮最终一致评审（`COUNCIL_R3.md`）与对抗评审（`ADVERSARIAL.md`）。
