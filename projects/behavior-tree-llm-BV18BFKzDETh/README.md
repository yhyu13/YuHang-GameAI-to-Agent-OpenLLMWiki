# 游戏 AI 行为树（Behavior Tree）：从代码实战到 LLM / Jev 决策模型

原片：[游戏AI行为树（Behavior Tree）：代码实战](https://www.bilibili.com/video/BV18BFKzDETh)（UP 主：索拉斯的熔炉，156.5 秒，852×480，无字幕轨）。

一句话：把原片的 156.5 秒最小行为树内核（BTStatus / Sequence / Selector / Decorator / Running / Tick 脉冲）扩展成一套可复用资产：**tier0 技能** + **14 页 PPT** + **244 秒 Edge-TTS 口播 MP4** + **AI 小镇（宝可梦馆主）single HTML demo** + **Spec 进度 workbench** + **产品/技术手册与对接角色清单**。

## 产出

| 产出 | 位置 | 规模/说明 |
|---|---|---|
| Skill 包 | `skill/game-ai-behavior-tree-llm/`（已入 vault `SKILL/game-dev/tier0/` 与 `~/.agents/skills/`） | SKILL.md + 4 references + 4 scripts + 3 templates + 2 examples（14 文件）；容量分 **10.0**；selftest **155/155**；compile_tree.py 新增 |
| PPT 课件 | `ppt/deck.pptx`、`ppt/preview/` | 14 页，13.33×7.5 in，check_deck PASS；预览截图 s01–s14 |
| 口播片 | `reel/out/README.md（成片不入库，链接说明）` | 244.37s，1920×1080，30fps，7331 帧，30.3MB；Edge-TTS zh-CN-YunyangNeural；verify PASS |
| AI 小镇 demo | `demo/index.html` | 单文件离线（约 212KB）；8 馆主、BT 运行时、LLM 编译器、Jev 决策卡；Playwright 全过（lead 23/23、smoke ALL PASS、security PASS） |
| Spec Workbench | `workbench/index.html` | 单文件：依赖图、架构图、进度 16/16、任务表、council 状态 |
| 调研 | `docs/RESEARCH.md`、`$YH_KB_RESEARCH/game-ai-behavior-tree-llm/` | 原片拆解 + Jev/PORTAL/Text2BT/AI Town 来源（2026-12-17） |
| Spec/进度 | `docs/spec/`、`docs/SPEC_TRACKER.md` | 问题、计划、任务、完成度、session 计划、Mermaid 依赖图 |
| 评审 | `docs/reviews/` | R1/R2/R3（3 模型）+ 对抗评审 + 汇总 + 安装回执 |
| 手册 | `docs/handoff/` | `PRODUCT_MANUAL.md`、`TECHNICAL_MANUAL.md`、`ROLES/`（5 个角色执行清单） |
| 验收 | `docs/ACCEPTANCE.md`、`tests/verify_all.py` | 11/11 检查 PASS；每条命令与输出留档 |
| 源 | `source/` | source.mp4、source.meta.json、逐字稿 raw 68 段 + clean 14 行带时间码 |

## 怎么打开 / 复现

```powershell
# 总验收（skill 自测 + 容量分 + 口播/PPT 闸门 + demo/workbench Playwright）
python tests/verify_all.py

# Skill 自测（在 skill 目录）
python scripts/selftest.py                          # SELFTEST PASS: 155/155
python scripts/validate_bt.py templates/example_tree.json
python scripts/compile_tree.py --intent "血量低于 30 先治疗，否则巡逻"
```

浏览器直接打开 `demo/index.html` 与 `workbench/index.html` 即可（无需服务器）。

## 核心结论（三层架构）

- **行为树（原片 156.5 秒）**：确定、可检查、可打断的执行闭环；`Running` 跨 tick 续跑；`Selector` 每 tick 重评估并支持高优先级抢占。
- **LLM 慢层**：根据工具目录（Action / Condition / Choice / Noul / Score 的 JSON Schema）把自然语言编译成树 JSON → 校验（深度 ≤ 8、节点 ≤ 64、参数范围、白名单）→ 热插拔 / 回退旧树；失败自动修复 1 次；新增 `compile_tree.py`。
- **决策模型快层（Jev 式）**：`Noul`（是否）、`Choice`（择一）、`Score`（打分）处理热路径优先级；异步预算不替代每 tick；Jev 延迟/费用为公开报道数字（非实测），demo 里的延迟数字标为「模拟」。
- **AI 小镇映射**：8 位关都道馆馆主（小刚/小霞/马志士/莉佳/阿桔/娜姿/夏伯/坂木）各带黑板 + 行为树 + 动态重规划；默认离线规则编译器，可填 OpenAI 兼容 endpoint（Key 仅内存；仅允许 https 或 localhost/127.0.0.1 的 http，禁用明文 http）。

## 评审与安装

| 轮次 | 结果 | 关键问题/修复 |
|---|---|---|
| R1（3 模型） | 7.07 MEDIUM / 7.25 MEDIUM / 5.95 LOW | 8 组 P1：热插拔未校验、瞬态未清理、Running 不抢占、参数无范围、黑板保留键、示例树逻辑、回滚/编译器缺失、catalog 不一致 → 全部修复（137/137） |
| R2（3 模型） | 8.33 MEDIUM / 8.82 HIGH / 8.12 LOW | 最后 3 个 P1：构造器 initial_state 绕过、rollback_to 未校验、异常回滚未还原黑板 → 修复（155/155） |
| **R3（3 模型）** | **9.36 / 9.29 / 9.20 一致 HIGH，0 P0 / 0 P1** | 残余 3 条 P2 已记录（不阻塞） |
| 对抗评审 | 初评 7.2 MEDIUM → 修复 → 复验 | 修复：demo 禁止非本地 http 发送 API Key、修复 userinfo 绕过（new URL）、Jev 延迟标「模拟」、文档/工作台同步 |

- 入库：`SKILL/game-dev/tier0/game-ai-behavior-tree-llm`；`skill-tiers.txt` 增 `game-ai-behavior-tree-llm|A`；manifest 118 skills；sync 安装；`verify-install` → match=118 mismatch=0 missing=0；`compare-skill` → Match True。详见 `docs/reviews/INSTALL_RECEIPT.md`。
- 评审明细：`docs/reviews/COUNCIL_R1.md`、`COUNCIL_R2.md`、`COUNCIL_R3.md`、`ADVERSARIAL.md`、`COUNCIL_SUMMARY.md`。

## 已知边界

- 原片只讲最小行为树内核，**不包含 LLM/Jev**；后者为本项目延伸设计与外部调研。
- demo 默认使用离线规则编译器模拟 LLM 输出；真实 LLM/Jev 需自行配置端点或服务端代理。
- 本机无 PowerPoint/LibreOffice，PPT 预览为 pptx 真实几何生成的 HTML 截图。
- 未执行 git commit/push；未修改他人沉淀条目与 INDEX。
