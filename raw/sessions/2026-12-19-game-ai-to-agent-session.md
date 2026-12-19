# 会话证据：行为树 → 传统游戏 AI → Agent 能力（2026-12-17 ~ 2026-12-19）

## 1. 已完成项目 A：behavior-tree-llm-BV18BFKzDETh

位置：`projects/behavior-tree-llm-BV18BFKzDETh/`

- 原片：BV18BFKzDETh，156.5 秒，852×480，无字幕轨，faster-whisper 转写 68 段。
- 技能：`skill/game-ai-behavior-tree-llm/`，AgentSkillsVault 结构容量分 10.0，安装到 tier0；自测 155/155 PASS。
- 评审：3 个独立模型 3 轮：R1 7.07/7.25/5.95（MEDIUM/MEDIUM/LOW）→ 修复 → R2 8.33/8.82/8.12 → 修复 → R3 9.36/9.29/9.20 一致 HIGH，0 P0/P1；另有对抗评审发现并修复 demo http 明文 Key 与 userinfo 绕过。
- 产物：14 页 PPT（check_deck PASS）；244.37 秒 1920×1080 Edge-TTS 口播片（verify PASS）；AI 小镇×宝可梦馆主 single HTML demo（Playwright 23/23 PASS + smoke ALL PASS + security PASS）；spec workbench；产品/技术手册与 5 角色清单；verify_all.py 11/11 PASS。
- 关键结论：行为树内核（BTStatus / Sequence / Selector / Decorator / Running / Tick）可作为确定性执行骨架；LLM 只做慢规划/编译；Jev 式 Noul/Choice/Score 做快判断。

## 2. 已完成项目 B：agent-bt-loop-demo（最小可套用 Agent Loop 骨架）

位置：`projects/agent-bt-loop-demo/`

- 核心文件：`bt_agent/bt_core.py`（Status / Blackboard / Sequence / Selector / Retry / Inverter / RepeatForever / Runtime 快照回滚 / hot_swap / last_known_good）；`bt_agent/agent.py`（compile_tree 白名单校验、AgentLoop、pending replan 热替换）。
- 场景 A 数学辅导（`demos/demo_math_tutor.py`）：查公式工具瞬时失败 2 次被 Retry 接住 → 计算后端崩溃触发 tick_exception → 黑板快照 + 树索引 reset 回滚 → 异步计算 Running 跨 tick → 验算 → 作答 20%；LLM 只调用 1 次。
- 场景 B single HTML 小游戏（`demos/demo_html_game.py`）：写文件工具第一次 file lock 失败重试 → v1 测试报 missing(score, restart) → 触发 replan → LLM 生成 v2 计划热替换 → patch → 测试 Running→PASS → 交付真实产物 `demos/out/snake.html`；LLM 调用 2 次、replans=1。
- 场景 C 中断与回滚（`demos/demo_interrupt_rollback.py`）：Selector 每 tick 从 0 重评估，第 3 tick 高优先级 interrupt 分支抢占正在 Running 的长任务并清 scratch；坏计划 hot_swap 后工具崩溃 → 自动回滚 last_known_good 旧树 + 黑板恢复，下一 tick 旧树正常完成。
- 验收：`tests/test_demo.py` → TOTAL 32 checks PASSED；`run_demo.py` 生成 `out/trace-report.html`（Playwright 校验 0 console error）。
- 一项重要踩坑（已写入 agent-sink）：异常回滚只恢复黑板不 reset 树索引 → Sequence._idx 仍停在崩溃子节点，下一 tick 会跳过已回滚步骤；修复为同时 reset root 与 last_known_good。

## 3. 能力矩阵摘要（详见 reports/deep-research-game-ai-for-agents.md 与 projects/agent-bt-loop-demo/CAPABILITY_MATRIX.md）

- 最适合 BT 骨架：长任务研究/每日简报、代码/HTML 技术开发循环、浏览器自动化、客服/教务多轮流程、实时游戏 NPC。
- 混合：数学辅导 personal agent（多工具+验算+可打断时有增益；单次纯问答不适合）、开放研究（BT 只做外层护栏）。
- 不适合：创意写作/头脑风暴/陪伴聊天、单次翻译/事实问答/分类、纯 DAG 固定流程。

## 4. 对外部写操作的边界

- 技能入库：`$YH_KB_SKILLS/SKILL/game-dev/tier0/game-ai-behavior-tree-llm` 与 `~/.agents/skills/`（verify-install MATCH）。
- 调研归档：`$YH_KB_RESEARCH/game-ai-behavior-tree-llm/`。
- 沉淀：`$YH_KB_SINK/inbox/` 本次新建条目 2 条（未改他人目录/INDEX）。
