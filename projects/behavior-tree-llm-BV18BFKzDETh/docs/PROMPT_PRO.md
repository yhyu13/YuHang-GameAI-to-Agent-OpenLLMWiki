# Prompt Pro · 改写后的执行提纲

> 原请求：用户给出多段中英混合任务（下载 B 站 BV18BFKzDETh → 总结成高分 skill → PPT → EdgeTTS 口播 MP4 → 3 个不同模型 subagent 评审 2 轮 + 对抗评审 → 入 AgentSkillsVault → 沉淀 agent-sink 与 AI-Scrape-Research → 调研行为树 × LLM/Jev 决策模型 → AI 小镇 + 宝可梦馆主 single HTML demo → SpecKit swarm、spec 进度表、Mermaid 依赖图、S0..Sn 并行计划、chart、3 council 2 轮、对抗评审 → 产品/技术手册 + 对接角色文件夹 → workbench 单页 HTML → prompt-pro 二次改写再 swarm）。

## 目标
把《游戏AI行为树（Behavior Tree）：代码实战》(BV18BFKzDETh，156.5 秒) 转成一套可复用交付：tier0 高分 skill、PPTX 课件、Edge-TTS 口播 MP4、行为树 × LLM/决策模型调研、AI 小镇 + 宝可梦馆主 single HTML 可交互 demo、SpecKit spec 与进度 workbench、产品手册 + 技术手册 + 对接角色执行清单，并完成入库、安装与沉淀。

## 验收（可判据）
- 视频：`source/source.mp4` 存在，ffprobe 时长 156.5s；逐字稿 68 段中文。
- Skill：`SKILL/game-dev/tier0/game-ai-behavior-tree-llm` 存在；`score_skills.py` 评分 ≥ 9.0；3 个不同模型 reviewer × ≥ 2 轮达成一致 HIGH，并另有 1 轮 adversarial critic 通过；安装进 vault 与 `~/.agents/skills` 并有 verify 回执。
- PPT：pptx 存在且 ≥ 10 页，`check_deck.py` PASS。
- MP4：1920×1080、30fps、含 EdgeTTS 中文口播与字幕，ffprobe 校验通过，`check_frames.py` / `check_narration.py` PASS。
- Demo：单个 HTML 文件；Playwright 通过加载 / 选择馆主 / 生成行为树 / tick 运行 / 日志变化 / 截图；含宝可梦馆主名与 AI 小镇场景。
- 调研：`docs/RESEARCH.md` + `AI-Scrape-Research` 新增目录，含来源链接与获取日期。
- 沉淀：`agent-sink` 新增 1 条 `new-entry`，不改他人文件与 INDEX。
- Spec：spec.md / plan.md / tasks.md + Mermaid 依赖图 + 完成度表 + chart + `workbench/index.html` 单页。
- 手册：`docs/handoff/PRODUCT_MANUAL.md`、`TECHNICAL_MANUAL.md`、`ROLES/*.md`，人类可读。
- 最终回答：说明 spec 是否全部完成（未完成列出）、是否有待 review task；表格含当前/上次完成度与状态。

## 范围
做：下载/转写、调研、skill 编写与评审入库、PPT、口播 MP4、demo、workbench、spec 文档、handoff 手册、沉淀、验收测试。
不做：不改全局仓库无关文件；不跑 git 提交/推送；不伪造评审分数；不把未验证项写成已验证。

## 约束
- 沉淀池只新建属于自己的目录；不手改 INDEX；不硬编码盘符路径（用 env）。
- 评审必须是独立 subagent、不同模型；对抗评审明确挑刺。
- 网络检索结论必须带来源与获取日期。

## 输出
项目目录下全部文件 + 最终中文回答（含改写提纲、进度表、mermaid 依赖图、chart、评审表、未完成/阻塞列表）。
