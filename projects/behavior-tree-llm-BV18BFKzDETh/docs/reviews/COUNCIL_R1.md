# Council 第 1 轮独立评审（3 个不同模型）

日期：2026-12-17/18
对象：`skill/game-ai-behavior-tree-llm/`（修复前 v1.0.0 初版，容量分 10.0）
评审方式：3 个完全独立的 subagent，不同模型，各自通读技能包并实跑 `selftest.py` / `validate_bt.py` 与边界探针；只读不改文件。

| 评审员 | 模型 | 结论 | 分数 | 契约 | 可执行 | 抗错 | 恢复 | 边界 | 诚实 | 维护 |
|---|---|---|---|---|---|---|---|---|---|---|
| Reviewer-LunaOpenAI | openai/gpt-6-luna | MEDIUM | 7.07 | 8.60 | 7.30 | 5.80 | 6.00 | 6.80 | 7.00 | 7.80 |
| Reviewer-Inherit | 继承 Lead 模型 | MEDIUM | 7.25 | 7.60 | 7.20 | 6.30 | 6.00 | 8.50 | 7.40 | 7.40 |
| Reviewer-Luna56 | gpt-5.6-luna | LOW | 5.95 | 6.50 | 6.00 | 5.00 | 4.50 | 6.00 | 6.50 | 7.00 |

**一致结论**：无 P0，但未达 HIGH（<8.5 且有 P1）。三位评审员共同指向同一组缺陷。

## 合并 P1（全部已列入修复清单）
1. **运行时/热插拔未接入校验器**：`bt_runtime.py` CLI 直接加载执行；`hot_swap` 不 validate、不预检 tool provider；深度 9 树 validator 拒绝但 runtime CLI exit 0；missing_tool noul / 1-option score / threshold=99 能替换成功，下 tick 才 BuildError。
2. **热插拔不清理瞬态黑板键 + 中断残留**：`_attack_pending` 替换后仍为 1，新树跳过前摇直接结算；`_attack_player` 目标消失 / `retreat` 路径也不清零。
3. **Running 抢占语义与文档不符**：Selector 遇 Running 保留索引、不重评估更高优先级；攻击 Running 中 hp 降至 1 仍继续攻击而不切低血分支。
4. **参数无范围 / 非有限数 / 超大整数**：windup_ticks=1000000 通过并长期 Running；Infinity/NaN 通过校验；threshold=10**400 抛未捕获 OverflowError；正则 ^...$ 可被末尾换行绕过。
5. **黑板保留键无保护**：`store_as:"hp"` 校验通过后 tick 抛 ValueError；`initial_state:{"hp":"oops"}` 验收通过后崩溃；`initial_state:{"_attack_pending":1}` 可跳过前摇。
6. **默认示例树与 prompt-to-tree 示例 2 逻辑错误**：`LocateOrEngage` 的 Inverter(IsLowHealth) 恒真导致 FindPlayer 永不执行、target=null 仍攻击；低血分支 ShouldFlee 恒真 → 4 tick 全是 Retreat，Heal=0 死循环。
7. **自动回退/审计/编译器流程无实现**：tick 无 try/except、异常不回滚、无 last-known-good；文档描述的编译/修复重试/审计编排包内无可调用实现。
8. **catalog 与运行时注册表不一致**：validator 接受自定义 catalog 里的 ghost_noul，但 runtime 未注册，构建后 tick 才炸。

## 合并 P2
- `examples/prompt-to-tree.md` 示例 2 同样结构错误；提示词模板「低优先级应急分支放前面」与优先级规则矛盾。
- Choice 选出的 `attack_plan` 未被 `_attack_player` 消费（两棵树伤害相同）；score_target 切目标未绑定各自血量。
- schema 与 validator 漂移（name 非空、comment ≤300 等）；catalog 自检缺 description/required bool/default 类型。
- score threshold 未夹紧/非有限分数未检查；selftest 元数据写「25 个负例」实际 27 次，缺上述回归用例。

## 初版自测（评审员亲自运行）
- `python scripts/selftest.py` → `SELFTEST PASS: 52/52 checks passed`（exit 0）
- `python scripts/validate_bt.py templates/example_tree.json` → `PASS combat_ai_default`（17/64 节点，深度 6/8，exit 0）
- `node --experimental-transform-types examples/combat-ai.ts` → 6 tick 正常输出（exit 0）

→ 修复后进入第 2 轮评审（`COUNCIL_R2.md`），并要求 3 个不同模型一致 HIGH。
