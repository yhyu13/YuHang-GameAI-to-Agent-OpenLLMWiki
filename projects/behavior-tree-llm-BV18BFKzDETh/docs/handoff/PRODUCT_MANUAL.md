# 产品手册（Product Manual）

> 项目：Behavior Tree × LLM 交付（源片 BV18BFKzDETh）
> 读者：需求方、项目负责人、对接人。看完这一份，你应该知道「要解决什么、我们给了什么、怎么用、怎么验、边界在哪」。
> 配套文档：技术实现细节见 `docs/handoff/TECHNICAL_MANUAL.md`；每个对接角色的执行清单见 `docs/handoff/ROLES/`。

## 1. 一句话结论

我们把一支 156.5 秒的 B 站教程《游戏AI行为树（Behavior Tree）：代码实战》做成了一套**可复用、可演示、可交接**的交付：一个 tier0 技能（结构容量分 10.0，多模型评审通过）、14 页 PPT、244 秒 Edge-TTS 中文口播 MP4、一个「关都 AI 小镇 × 宝可梦馆主」single HTML 交互 demo、一份 spec 进度 workbench，以及这套产品/技术手册与角色清单。

## 2. 目标需求 → 解决方案对照

| 原始诉求 | 我们怎么解决 | 产物位置 | 怎么确认 |
|---|---|---|---|
| 下载视频、总结成 skill | yt-dlp 取源 + faster-whisper 转写 68 段；提炼原片 7 个核心概念并扩展「BT × LLM/Jev」工程方法，写成 skill 包 | `skill/game-ai-behavior-tree-llm/` | `python scripts/selftest.py` → 155/155 PASS；容量分 10.0 |
| 做成 PPT | 14 页中文课件（cover/statement/points/steps/compare/quote/closing），从原片内核讲到 LLM/Jev 分层与 demo | `ppt/deck.pptx`（预览 `ppt/preview/`） | `check_deck.py` → PASS slides=14 |
| 用 EdgeTTS 做口播 MP4 | 12 段口播稿（963 字，Edge-TTS zh-CN-YunyangNeural）+ 1920×1080 画布动画 + 7331 帧逐帧渲染 | `reel/out/final.mp4` | `pipeline.py --only verify` → verify PASS |
| 调研传统游戏 AI（行为树等）如何与 LLM/Jev 决策模型结合 | 外部检索 Jev / Spring AI DecisionModel / PORTAL / Text2BT / HTN+BT / Generative Agents；给出「慢层 LLM 规划 → 结构层 BT 执行 → 快层 DecisionModel 判定」三层架构 | `docs/RESEARCH.md`；`AI-Scrape-Research/game-ai-behavior-tree-llm/` | 来源链接 + 获取日期 2026-12-17；明确标注未实测项 |
| 动态生成决策树、只给工具让 LLM 编排 | 工具目录（Action/Condition/Choice/Noul/Score 的 JSON Schema 白名单）→ 编译器输出树 JSON → 校验器（深度/节点数/白名单/参数）→ 热插拔/回退 | skill 的 `references/llm-tree-compiler.md` + `scripts/validate_bt.py` + `templates/` | `validate_bt.py templates/example_tree.json` → PASS |
| 出一个 AI 小镇风格、宝可梦道馆馆名的 single HTML demo | `demo/index.html`：常磐夜巡 AI Town，8 位馆主，行为树运行时 + 动态树编译 + Jev 风格决策节点 + 黑板/日志/可视化 | `demo/index.html`（单文件离线可开） | Playwright 测试 + 截图（见 `docs/ACCEPTANCE.md`） |
| 3 个完全独立的 subagent（不同模型）评审 skill，≥2 轮达成一致，另加对抗评审 | 3 个独立不同模型 reviewer 两轮评审 + 1 轮 adversarial critic；问题清单与复评记录留档 | `docs/reviews/` | 评审汇总表：见 `docs/reviews/COUNCIL_SUMMARY.md` |
| 确保 high tier / high rating 并安装到 AgentSkillsVault | 结构容量分 10.0 → 放 `SKILL/game-dev/tier0/`；写 tier 表；重建 manifest；同步到主 store 与各视图；verify-install 回执 | AgentSkillsVault；`~/.agents/skills/` | `verify-install.ps1` 输出；`docs/ACCEPTANCE.md` |
| 沉淀 learning 到 agent-sink、网络搜索放 AI-Scrape-Research | agent-sink 新建独占条目；AI-Scrape-Research 新建调研目录与证据 JSON | `$YH_KB_SINK/inbox/...`；`AI-Scrape-Research/game-ai-behavior-tree-llm/` | 文件存在 + 不修改他人目录/INDEX |
| SpecKit swarm / spec 进度 / 依赖图 / session 计划 / 3 council 2 轮 / 手册 / workbench | `docs/spec/` + `docs/SPEC_TRACKER.md` + `workbench/index.html`（架构图、依赖图、进度表、任务清单） | `workbench/index.html` | 浏览器打开 workbench 单页；Playwright 截图 |
| prompt-pro 改写并应用 | prompt-pro 五槽位提纲写在最前面，按提纲执行 | `docs/PROMPT_PRO.md` | 交付与提纲逐条对齐 |

## 3. 核心方案（一页读懂）

**原片教了什么（156.5 秒）**
1. `BTStatus` 三态：Success / Failure / Running；Running 让异步动作跨多个 Tick 而不阻塞。
2. 抽象基类 `BTNode` 只有一个 `tick()`，是整棵树的唯一动力源。
3. `Sequence` = 逻辑与（成功才继续，失败立即中断）。
4. `Selector` = 逻辑或 + 优先级（成功或 Running 就返回，不再往下看）。
5. 叶子：`Condition`（布尔→成功/失败）、`Action`（可返回 Running 动态进度）。
6. 装饰器：`RepeatForever`（无视子节点结果，始终 Running）、`Inverter`（成功/失败对调）。
7. 实战树 `CombatAI`：`RepeatForever(Sequence(Selector(Inverter(IsLowHealth), FindPlayer), AttackPlayer))`，用 `setInterval` 每秒 Tick。

**原片没讲、我们补上的（延伸设计）**
- 行为树的短板：节点要人写、不懂自然语言与开放语义、不会长程规划/记忆、优先级靠手写。
- **LLM 慢层**：当规划器/编译器 —— 给一份「工具目录」（能用的 Action / Condition 及参数），把自然语言意图编译成合法的行为树 JSON，经校验后热插拔；失败时回退旧树。
- **决策模型快层（Jev 式）**：用 `Noul`（是否）、`Choice`（择一）、`Score`（打分）三种类型化原语，替代自由文本，承担 Tick 里的高频优先级判断；延迟是异步预算，不能替代每帧 Tick。
- 一句话：**LLM 决定"做什么"（慢），行为树决定"怎么按 tick 执行"（稳），决策模型决定"此刻选哪支"（快）。**

**AI 小镇 demo 怎么玩**
1. 用浏览器直接打开 `demo/index.html`（单文件，无外部依赖）。
2. 在左侧/地图选择一位馆主（小刚·岩石、小霞·水、马志士·电、莉佳·草、阿桔·毒、娜姿·超能、夏伯·火、坂木·地面）。
3. 在「LLM 编译器」输入自然语言指令（或用示例），点「生成行为树」→ 看到生成的树 JSON 与校验结果，挂载到该馆主。
4. 点播放 / Tick 一次，看树节点高亮（成功/失败/运行中）、黑板数值、Jev 决策卡与执行日志变化。
5. 点事件按钮（玩家靠近/发起挑战/血量低/天气变化/出示徽章）→ 触发重规划或行为切换。
6. 说明：默认使用离线规则编译器模拟 LLM 输出；可在设置里填兼容 OpenAI 的 endpoint 与 Key（仅页面内存，不落盘；仅允许 https://，localhost/127.0.0.1 可用 http://，非本地 http 会明文传输 Key 因此被拒）。Jev 决策卡上的延迟是前端模拟值（页面有“模拟”标注）。

## 4. 交付物地图

| 产物 | 路径 | 说明 |
|---|---|---|
| 源视频 + 元数据 | `source/source.mp4`、`source/source.meta.json` | 156.5s，852×480 原片 |
| 逐字稿 | `source/transcript/` | raw 68 段 + clean 14 行带时间码 |
| 调研 | `docs/RESEARCH.md` | 原片拆解 + 外部来源 + 综合判断 |
| Skill | `skill/game-ai-behavior-tree-llm/`（已在 vault：`SKILL/game-dev/tier0/`） | SKILL.md + 4 references + 3 scripts + 3 templates + 2 examples |
| PPT | `ppt/deck.pptx`、`ppt/preview/` | 14 页 + 真实几何预览 |
| 口播片 | `reel/out/final.mp4`、`reel/narration.json`、`reel/index.html` | 244.37s、1080p、30fps、30.3MB |
| Demo | `demo/index.html` | 单文件 AI 小镇 |
| Workbench | `workbench/index.html` | 单文件 spec 架构/进度/任务视图 |
| Spec | `docs/spec/spec.md`、`plan.md`、`tasks.md`、`docs/SPEC_TRACKER.md` | 要解决的问题、计划、任务、进度 |
| 评审 | `docs/reviews/` | 3 模型 R1/R2 + 对抗评审 |
| 验收 | `docs/ACCEPTANCE.md` | 每条验收命令与实测输出 |
| 手册 | `docs/handoff/` | 本文件 + 技术手册 + `ROLES/` |

## 5. 验收摘要

见 `docs/ACCEPTANCE.md`（逐条命令与输出）。关键结果：
- 视频链：`pipeline.py --only verify` → `verify PASS`（1920×1080 / 30fps / 244.37s / 30.3MB）。
- 技能：`selftest.py` → 155/155 PASS；`validate_bt.py` → PASS；容量分 10.0。
- 评审：3 模型两轮一致 + 对抗评审通过（明细见评审汇总）。
- Demo：Playwright 加载/生成树/Tick/日志/截图通过（截图在 `docs/screenshots/`）。

## 6. 边界与诚实说明

- 原片只讲最小行为树内核，**没有任何 LLM / Jev 内容**；LLM/Jev 属于本项目延伸调研与设计，文档里逐处标注【原片】/【延伸设计】/【外部报道】。
- Jev 的 275–310ms 与成本数字来自公开媒体转述，不是本项目实测。
- Demo 默认是**离线规则编译器**模拟 LLM 生成树；真 LLM 端点需用户自行提供（页面设置，仅内存）。若浏览器直连被 CORS 拦截会自动回退离线。
- 本机没有 PowerPoint/LibreOffice，PPT 预览由 pptx 真实几何生成 HTML 再截图，不是 PowerPoint 渲染。
- 未执行 git commit/push；未修改他人沉淀条目与 INDEX。

## 7. 下一步建议

1. 产品/运营：先看 `workbench/index.html` 与 `ppt/preview/` 了解全貌，再看收口问题清单。
2. 若要把 demo 接到真实 LLM：在页面设置里填 endpoint + Key，或把离线规则编译器换成服务端代理（避免前端暴露 Key）。
3. 若要扩展到真实引擎：参考 skill 的 `references/ai-town-integration.md`，把引擎的 Behavior Tree/Blackboard 与本技能 JSON DSL 做映射。
