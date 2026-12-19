# 验收记录（Acceptance）

日期：2026-12-18。总验收：`python tests/verify_all.py` → **SUMMARY: 11/11 checks passed · VERIFY_ALL: PASS**。

## 1. 源视频与逐字稿
- `ffprobe source/source.mp4` → 156.5s，852×480。
- faster-whisper small 转写：`source/transcript/transcript_raw.txt` 68 段；整理 `transcript_clean.txt` 14 行带时间码（00:00–02:36）。
- 源元数据 `source/source.meta.json`：bvid BV18BFKzDETh，title 游戏AI行为树（Behavior Tree）：代码实战，owner 索拉斯的熔炉。

## 2. Skill 包（`skill/game-ai-behavior-tree-llm/`）
| 检查 | 命令（在 skill 目录） | 结果 |
|---|---|---|
| 自测 | `python scripts/selftest.py` | **SELFTEST PASS: 155/155 checks passed**（exit 0） |
| 示例树校验 | `python scripts/validate_bt.py templates/example_tree.json` | **PASS combat_ai_default**，节点 15/64，深度 6/8，exit 0 |
| 离线编译器 | `python scripts/compile_tree.py --intent "..."` / `--help` | exit 0；intent 首次通过 repairs=0；faulty candidate attempts=2 repairs=11 |
| TS 示例 | `node --experimental-transform-types examples/combat-ai.ts` | exit 0，6 tick，targetHp 24 |
| 容量分 | `score_skills.py --root skill --out .score_tmp --date 2026-12-18` | **score 10.0**（A 3.0 / B 2.0 / C 2.0 / D 2.0 / E 1.0；13 refs 0 死链）；skill 目录 14 个文件 |

## 3. PPT 课件（`ppt/deck.pptx`）
- `check_deck.py ppt/deck.pptx --duration 156 --transcript source/transcript/transcript_clean.txt` → **PASS slides=14 size=13.33x7.50 in**
- 预览：`ppt/preview.html` + `ppt/preview/s01.png … s14.png`（从 pptx 真实几何生成）。

## 4. 口播 MP4（`reel/out/final.mp4`）
- `pipeline.py . --only verify` → **verify PASS**
  - source BV18BFKzDETh 156.5s 852x480
  - reel 244.37s / 12 段 / 30 fps / 7331 帧
  - narration 963 字 / 4.11 字/秒 / voice zh-CN-YunyangNeural
  - mp4 1920x1080 30/1 244.37s 30.3 MB
  - check_narration.py（含 timeline 参数）、check_frames.py、check_deck.py 全通过。

## 5. Single HTML Demo（`demo/index.html`）
- Lead 独立 Playwright：`python tests/verify_demo_lead.py` → **TOTAL 23 FAIL 0 · DEMO ACCEPTANCE: PASS**
  - 8 馆主 token / 8 roster 按钮 / 8 道馆；调试 API `window.__btDemo` 完整
  - 无效指令被拒且不挂树；example-1 生成 17 节点树并校验通过挂载到小霞
  - 3 次 Tick：tick 0→3，日志 3→6，HP 86→92；黑板/决策卡可见
  - 发起挑战 → 下一 Tick 进入「战斗中」；Jev Choice 选中「水枪 ×2」；自动重规划完成
  - 播放/暂停切换；移动端 390px 横向溢出 0px；0 console error
- Demo 作者冒烟：`python tests/demo_smoke.py` → **SMOKE RESULT: ALL PASS**（~6s；含 320px/390px、prefers-reduced-motion、事件→子树失败→重规划）
- 安全回归：`python tests/verify_demo_security.py` → **DEMO SECURITY: PASS**
  - 非本地 http endpoint 被拒并提示明文风险；`http://127.0.0.1:8080@attacker.example/v1` userinfo 绕过被拒；localhost http（无 key）与 https 允许
- 截图：`docs/screenshots/demo-desktop.png`（1280×800）、`demo-mobile.png`（390×844）。

## 6. Spec Workbench（`workbench/index.html`）
- `python tests/verify_workbench.py` → 无 console error；依赖图/架构图/历史图渲染；sessions 8/8 done；任务 16/16 done（100%）；待 review 0；移动端 390px 横向溢出 0px。
- 截图：`docs/screenshots/workbench-desktop.png`、`workbench-mobile.png`。

## 7. 调研与沉淀
- 调研：`docs/RESEARCH.md` + `$YH_KB_RESEARCH/game-ai-behavior-tree-llm/{RESEARCH.md,search-evidence.json}`；AI-Scrape-Research README 已加索引条目。
- 沉淀：agent-sink 新条目 `inbox/2026-12-18/20261218-000126-agent-d5516f-手动下载视频接入-video-to-deck-reel：跳过-fetch-asr/entry.md`（只新建自己的目录，未改 INDEX）。

## 8. Skill 评审（3 个不同模型）
- **R1**：7.07 MEDIUM / 7.25 MEDIUM / 5.95 LOW → 8 组 P1 → 修复（137/137）。
- **R2**：8.33 MEDIUM / 8.82 HIGH / 8.12 LOW → 3 个 P1（构造器 initial_state、rollback_to 未校验、异常回滚黑板）→ 修复（155/155）。
- **R3（最终）**：**9.36 / 9.29 / 9.20 全部 HIGH，0 P0 / 0 P1**（平均 9.28）。见 `docs/reviews/COUNCIL_R3.md`。
- **对抗评审**：初评 7.2 MEDIUM；发现 demo 非本地 http 明文 Key（P1）→ 修复 + 发现 userinfo 绕过 → 用 `new URL()` 修复 + 回归；见 `docs/reviews/ADVERSARIAL.md`。

## 9. AgentSkillsVault 入库与安装
- 位置：`$YH_KB_SKILLS/SKILL/game-dev/tier0/game-ai-behavior-tree-llm`；`~/.agents/skills/game-ai-behavior-tree-llm`。
- `verify-install.ps1 -Manifest scripts/install-manifest.txt` → exit 0，**match=118 mismatch=0 missing=0**（本技能 MATCH）。
- `compare-skill.ps1` → **Match: True**（HashA = HashB = 4f333de5…）。
- 详见 `docs/reviews/INSTALL_RECEIPT.md`（含 vault 全局 verify-capacity 既有失败项说明）。

## 10. 自 review（Spec 完整性）
- 16/16 任务完成（100%）；待 review 任务 0；阻塞 0。见 `docs/spec/tasks.md`、`docs/SPEC_TRACKER.md`、`workbench/index.html`。


## 公开仓库说明

- 成片 reel/out/final.mp4（约 30MB）与 10GB+ 渲染帧/音频/原片 mp4 不随公开仓库提交；链接说明见 reel/out/README.md（原片：https://www.bilibili.com/video/BV18BFKzDETh ）。
- 本地复现时重跑流水线即可生成 mp4；verify_all 在无帧目录时改验成片占位说明并标注 frames 闸门 SKIP。
