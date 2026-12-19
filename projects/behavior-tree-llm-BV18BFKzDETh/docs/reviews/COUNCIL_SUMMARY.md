# 评审汇总（Council + Adversarial）

对象：`skill/game-ai-behavior-tree-llm/`（容量分 10.0，tier0）
评审方式：每轮 3 个全新独立 subagent、不同模型，只读评审 + 实跑命令与探针；另加 1 名对抗评审员（不同模型）攻击全部交付物。

## 轮次与分数

| 轮次 | Reviewer（模型） | Verdict | Score | P0 | P1 结论 |
|---|---|---|---|---|---|
| R1 | openai/gpt-6-luna | MEDIUM | 7.07 | 无 | 8 组 P1（运行时未校验、瞬态键、Running 抢占、参数范围、保留键、示例树、回滚/编译器、catalog 不一致） |
| R1 | 继承 Lead 模型 | MEDIUM | 7.25 | 无 | 同上 |
| R1 | gpt-5.6-luna | LOW | 5.95 | 无 | 同上（4 条 P1：hot_swap 校验、目录与注册表一致、瞬态清理、异常回滚） |
| R2 | openai/gpt-6-luna | MEDIUM | 8.33 | 无 | 构造器 initial_state 绕过；异常回滚未恢复黑板 |
| R2 | 继承 Lead 模型 | HIGH | 8.82 | 无 | 无 P1（P2：initial_state override / rollback_to 校验缺口等） |
| R2 | gpt-5.6-luna | LOW | 8.12 | 无 | 构造器 override；rollback_to 未校验；tick 异常黑板未还原 |
| **R3** | openai/gpt-6-luna | **HIGH** | **9.36** | 无 | 无 |
| **R3** | 继承 Lead 模型 | **HIGH** | **9.29** | 无 | 无（3 条 P2：审计字段/异常 trace/自然否定） |
| **R3** | gpt-5.6-luna | **HIGH** | **9.20** | 无 | 无 |
| 对抗评审初评 | openai/gpt-6-luna | MEDIUM | 7.2 | 无 | demo 非本地 http 明文发送 API Key |
| 对抗复验 | openai/gpt-6-luna | **HIGH** | — | 无 | 无（userinfo 绕过修复后复验通过） |

**R3 一致结论：3 个不同模型一致 HIGH（平均 9.28），0 P0 / 0 P1。**

## 关键修复轨迹
1. **R1 → 修复（v1.0.0 初版 → 137/137 自测）**：运行时入口/热插拔/rollback 强制 validate + provider 预检 + 原子替换 + last_known_good；参数范围（min/max）与有限数/超大整数；瞬态键清理；响应式 Selector 抢占；黑板保留键与 initial_state 语义检查；修正 example_tree 与 prompt-to-tree；tick 异常自动回滚；新增 compile_tree.py（意图/候选 → 校验 → 修复 1 次 → 审计 JSON）；catalog 自检；schema/validator 对齐；attack_plan 倍率与按目标记忆血量；selftest 补回归。
2. **R2 → 修复（137 → 155/155 自测）**：构造器 initial_state 覆盖走同一 validate_initial_state；rollback_to 先 validate+build 预检；tick 异常同时还原黑板快照（blackboard_restored=true）；history 上限 500；compile_tree bool("false")→False、threshold 字符串转数值、否定词（不要/别/禁止/避免攻击）避开 attack；prompt-to-tree 阈值口径统一。
3. **对抗评审 → 修复**：demo 禁止非本地 http 发送 Key（仅 https 或 localhost/127.0.0.1）、提示明文风险；Jev 延迟标「模拟」；workbench/handbook/ACCEPTANCE/RESEARCH 全部同步。

## 证据
- 评审记录：`COUNCIL_R1.md`、`COUNCIL_R2.md`、`COUNCIL_R3.md`、`ADVERSARIAL.md`
- 技能自测：155/155 PASS；validate_bt PASS（15/64，深度 6/8）；compile_tree.py --help exit 0；score_skills.py = 10.0
- 安装：`INSTALL_RECEIPT.md`（verify-install match=118 mismatch=0 missing=0；compare-skill Match True）
