# Council 第 3 轮 · 最终一致评审（修复后）

日期：2026-12-18
对象：`skill/game-ai-behavior-tree-llm/` v1.0.0（R2 的 3 个 P1 + 4 个 P2 修复后：selftest 155/155，容量分 10.0）
方式：3 个全新独立 subagent、不同模型；逐条复测 R2 剩余 3 个 P1 与 4 个 P2，并自由寻找新缺陷。

| 评审员 | 模型 | 结论 | 分数 | 契约 | 可执行 | 抗错 | 恢复 | 边界 | 诚实 | 维护 |
|---|---|---|---|---|---|---|---|---|---|---|
| R3-Reviewer-LunaOpenAI | openai/gpt-6-luna | **HIGH** | 9.36 | 9.50 | 9.50 | 9.50 | 9.60 | 9.30 | 9.00 | 9.00 |
| R3-Reviewer-Inherit | 继承 Lead 模型 | **HIGH** | 9.29 | 9.20 | 9.50 | 9.30 | 9.20 | 9.30 | 9.30 | 9.00 |
| R3-Reviewer-Luna56 | gpt-5.6-luna | **HIGH** | 9.20 | 9.20 | 9.35 | 9.30 | 9.45 | 9.10 | 9.05 | 8.90 |

**一致结论：三家全部 HIGH，0 P0，0 P1。** 平均分 9.28。

## 复测结果（三人一致确认 4 组全部已修）
1. **构造器 override**：`{"hp":"oops"}`、NaN/Inf、bool/负值、`{"_attack_pending":1}`、非 dict 与非法键均抛 `BuildError`；合法 `hp=15` 生效（tick1 撤退、tick2 治疗至 55）。
2. **rollback_to 校验**：`store_as="hp"`、`ghost_noul`、结构错误、校验通过但缺注册工具均 `BuildError`，root 对象身份 / tree_doc / 黑板逐项不变；合法 doc 切换成功并清 `_` 瞬态键。
3. **tick 异常回滚**：动作写 hp=7 后抛错 → tick 返回 Failure，恢复 last_known_good 与 tick 前黑板 hp=80，事件 `rolled_back=true` 且 `blackboard_restored=true`，下一 tick 正常。
4. **P2 四项**：1000 tick 仅保留 500 条（首条 tick=501），自定义上限 3→3 条，非法上限拒绝；`"false"`→False、`"0.5"`→0.5、`"2"`→1.0；`不要攻击 / 别攻击 / 禁止攻击 / 避免攻击 / do not attack / don't attack` 均不生成 `attack_player`；prompt-to-tree 示例阈值 25/0.5 与编译器输出一致。

## 残余 P2（不影响 HIGH，已记录）
- R3-Reviewer-Inherit：`rollback_to` 事件缺 `removed_transient_keys` 字段（审计字段与 hot_swap/rollback 不对称）；tick 异常时 `ctx.trace` 不含异常节点及祖先；编译器未识别自然否定"不想攻击"。
- R3-Reviewer-LunaOpenAI / Luna56：P2 无。

## 运行证据
- 三位均实跑：`selftest.py` → SELFTEST PASS: 155/155（exit 0）；`validate_bt.py templates/example_tree.json` → PASS combat_ai_default（exit 0）；`compile_tree.py --help` → exit 0。
- 独立探针：LunaOpenAI 12+2 项通过；Inherit 63 项断言全过（唯一 FAIL 为测试脚本自身假设错误）；Luna56 复测 1–4 PASS。
- 评审过程：R1（7.07/7.25/5.95）→ 修复 → R2（8.33/8.82/8.12）→ 修复 → R3（9.36/9.29/9.20 全 HIGH）。
