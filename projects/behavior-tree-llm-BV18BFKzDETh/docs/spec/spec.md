# Spec: Behavior Tree × LLM 交付（BV18BFKzDETh）

## 1. 要解决的问题
原视频《游戏AI行为树（Behavior Tree）：代码实战》只演示了 156.5 秒的最小 TypeScript 行为树实现，没有给出"如何复用到真实项目、如何与 LLM / 决策模型结合、如何讲解与演示"的完整交付。用户需要一条从视频到可复用资产、可展示作品、可交接文档的完整链路，并把技能沉淀到技能库达到 tier0/high rating。

## 2. 目标
- 交付一个 tier0 级 skill（`game-ai-behavior-tree-llm`），覆盖行为树最小内核 + LLM/Jev 决策模型结合 + 动态树生成 + 校验与回退。
- 交付课件 PPTX、Edge-TTS 中文口播 MP4、AI 小镇（宝可梦馆主）single HTML demo、spec 进度 workbench single HTML。
- 完成独立多模型评审（3 审查员 × ≥2 轮一致 + 1 轮对抗评审）、入库 AgentSkillsVault 与安装、agent-sink 与 AI-Scrape-Research 沉淀。
- 产出人类可读的 Product Manual / Technical Manual 与对接角色执行清单。

## 3. 需求
| ID | 需求 | 验收 |
|---|---|---|
| R1 | 视频取源与转写 | `source/source.mp4` 156.5s，逐字稿中文 ≥60 段 |
| R2 | 外部调研（BT × LLM / Jev / AI Town） | RESEARCH.md 含 ≥6 条来源与日期；AI-Scrape-Research 有对应目录 |
| R3 | 高分技能包 | `score_skills.py` ≥9.0（tier0），含 SKILL.md + references + scripts + templates/examples |
| R4 | 多模型独立评审 | 3 个不同模型 subagent 两轮达成一致 HIGH；另 1 轮 adversarial critic 无 P0/P1 |
| R5 | 入库与安装 | 进入 AgentSkillsVault `SKILL/game-dev/tier0/`，manifest/tier 表/同步/verify 通过 |
| R6 | PPT 课件 | ≥10 页，check_deck PASS，中文可读 |
| R7 | Edge-TTS 口播 MP4 | 1920×1080、30fps、含中文口播与字幕；check_narration/check_frames/verify PASS |
| R8 | Single HTML demo | AI 小镇 + 宝可梦馆主 + 动态行为树生成 + Tick 运行；Playwright 通过并截图 |
| R9 | Spec 进度可视化 | spec/plan/tasks、Mermaid 依赖图、S0–S7 session 计划、进度表、chart、workbench 单页 HTML |
| R10 | 沉淀 | agent-sink 新条目（不改别人的目录/INDEX） |
| R11 | 交接文档 | Product Manual + Technical Manual + ROLES 目录，人类可读 |
| R12 | 最终答复 | 回答 spec 是否全部完成、是否有待 review task，表格列完成度/进度/状态 |

## 4. 非目标
- 不改动全局仓库无关内容，不执行 git commit/push。
- 不实现真正的训练式 LLM 编译器；demo 的 LLM 编译器需明确标注离线规则版，可接外部 endpoint。
- 不伪造分数、不把未验证写成已验证。

## 5. 架构总览
```mermaid
flowchart LR
  V[视频 BV18BFKzDETh] --> T[转写/摘要]
  W[Web 检索 Jev/PORTAL/AI-Town] --> R[RESEARCH.md]
  T --> R
  R --> SK[Skill 包]
  SK --> CR[3-model Council R1/R2 + 对抗评审]
  CR --> INST[AgentSkillsVault tier0 安装]
  R --> DK[PPTX 课件]
  R --> RL[Edge-TTS 口播 MP4]
  R --> DEMO[AI 小镇 single HTML demo]
  SK --> DEMO
  INST --> DOC[Product/Technical Manual + ROLES]
  DEMO --> PW[Playwright 验收/截图]
  TASK[Spec/Tasks/Tracker] --> WB[Workbench single HTML]
  TASK --> DOC
```
