# Tasks

状态：`[x]` 完成 · `[ ]` 待办 · `[~]` 进行中 · `[R]` 待 review。

| ID | 任务 | 依赖 | 状态 | 证据 |
|---|---|---|---|---|
| T01 | 下载视频 + 转写 + 摘要（BV18BFKzDETh） | — | [x] | source/source.mp4 156.5s；transcript_raw.txt 68 段 |
| T02 | 外部调研（Jev / BT×LLM / AI Town） | — | [x] | docs/RESEARCH.md；AI-Scrape-Research/game-ai-behavior-tree-llm/ |
| T03 | Prompt Pro 改写提纲 | — | [x] | docs/PROMPT_PRO.md |
| T04 | Spec / Plan / Tasks 文档 | T01-T03 | [x] | docs/spec/ + 本文件 |
| T05 | Skill 包编写 | T01-T03 | [x] | skill/game-ai-behavior-tree-llm/（14 文件） |
| T06 | 3 模型评审 R1 → 修复 → R2 → 修复 → R3 一致 HIGH | T05 | [x] | COUNCIL_R1/R2/R3.md（R3 9.36/9.29/9.20 全 HIGH） |
| T07 | 对抗评审（不同模型）并修复 | T06 | [x] | docs/reviews/ADVERSARIAL.md；demo 安全修复 + userinfo 绕过修复 + 回归 PASS |
| T08 | 入 AgentSkillsVault（tier0）+ manifest/tier 表 + sync + verify | T06-T07 | [x] | INSTALL_RECEIPT.md（match=118 mismatch=0；compare-skill Match True） |
| T09 | PPT 课件（≥10 页 + 预览 + check_deck PASS） | T01-T03 | [x] | ppt/deck.pptx 14 页；check_deck PASS |
| T10 | 口播稿 + Edge-TTS + 时间轴 + 画布 + 渲染 + MP4 | T05 | [x] | reel/out/final.mp4 244.37s 1080p；verify PASS |
| T11 | Single HTML demo（AI 小镇 + 宝可梦馆主 + BT×LLM） | T01-T03 | [x] | demo/index.html |
| T12 | Playwright 验收 + 截图 | T11 | [x] | tests/（lead 23/23、smoke ALL PASS、security PASS）；docs/screenshots/ |
| T13 | Workbench single HTML（架构图/进度/依赖图） | T04 | [x] | workbench/index.html（16/16、8/8） |
| T14 | 沉淀 agent-sink + AI-Scrape-Research | T01-T07 | [x] | agent-sink 条目 + AI-Scrape-Research 目录 |
| T15 | Product Manual + Technical Manual + ROLES 文件夹 | T08-T12 | [x] | docs/handoff/PRODUCT_MANUAL.md、TECHNICAL_MANUAL.md、ROLES/ |
| T16 | 自验收 + 自 review spec + 进度汇总 | 全部 | [x] | docs/ACCEPTANCE.md、docs/SPEC_TRACKER.md、tests/verify_all.py |
