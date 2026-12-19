# Plan: 执行计划

## 会话划分（S0–S7）
- **S0（Lead，已执行）**：取源、转写、外部调研、Prompt Pro、Spec 文档。
- **S1（并行，依赖 S0）**：Skill 包编写（SKILL.md + references + scripts + templates + examples）。
- **S2（并行，依赖 S0）**：PPT 课件（deck.json + theme + build_deck + preview + check_deck）。
- **S3（依赖 S0/S1）**：口播稿、Edge-TTS、画布、时间轴、逐帧渲染、MP4 合成与闸门。
- **S4（并行，依赖 S0）**：AI 小镇 single HTML demo（行为树 + 规则编译器 + 决策模型 + 馆主）。
- **S5（并行，依赖 S0）**：Spec 进度 workbench single HTML（架构图 + 进度 + 依赖图）。
- **S6（依赖 S1）**：3 模型独立评审 R1 → 修订 → R2 达成一致；对抗评审 R_critic → 修复。由 Lead 调度 subagent。
- **S7（依赖全部）**：入 AgentSkillsVault + manifest/sync/verify、agent-sink、AI-Scrape-Research、handoff 文档与 ROLES、Playwright 验收、最终自审。

## 并行波次
1. **Wave 1**：S1、S2、S4 并行（Lead 同时做 S5 与文档）。
2. **Wave 2**：S3（口播片）与 S6-R1 并行。
3. **Wave 3**：S6-R2 与对抗评审；S7 集成验收。

## 依赖关系
```mermaid
graph TD
  S0[S0 取源/调研/Spec] --> S1[S1 Skill 包]
  S0 --> S2[S2 PPT]
  S0 --> S4[S4 DEMO]
  S0 --> S5[S5 Workbench]
  S1 --> S6a[S6 评审 R1: 3 模型]
  S6a --> S6b[S6 修订 + 评审 R2 一致]
  S6b --> S7a[S7 Skill 入库/安装]
  S6b --> S7b[S7 对抗评审 + 修复]
  S0 --> S3[S3 EdgeTTS 口播 MP4]
  S1 --> S3
  S7a --> S7c[S7 Handoff 手册/ROLES/验收/自审]
  S7b --> S7c
  S2 --> S7c
  S3 --> S7c
  S4 --> S7c
  S5 --> S7c
```

## 风险与对策
- 视频无字幕 → faster-whisper 本地转写（已绕过 PyAV bug：wave+numpy 输入）。
- 子 agent 上下文有限 → 提供文件路径与自包含任务，写入范围互不重叠（disjoint write set）。
- 评分脚本对相对链接敏感 → skill 内每个 `references/...` / `scripts/...` 引用都指向真实文件，不留占位词。
- Office 不可用 → PPT 预览由 pptx 真实几何生成的 HTML 截图（video-to-deck-reel 脚本）。
