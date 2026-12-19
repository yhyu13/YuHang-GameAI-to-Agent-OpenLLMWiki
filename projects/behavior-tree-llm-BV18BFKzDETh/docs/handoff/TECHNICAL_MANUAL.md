# 技术手册（Technical Manual）

> 读者：接手开发的工程师 / 维护技能库的人 / 复现交付的 agent。
> 配套：产品视角见 `docs/handoff/PRODUCT_MANUAL.md`；逐角色执行项见 `docs/handoff/ROLES/`。

## 1. 系统架构

```mermaid
flowchart TB
  subgraph 源["源与调研"]
    V[source/source.mp4 156.5s] --> TR[transcript_raw/clean]
    W[Web 检索: Jev / PORTAL / Text2BT / AI Town] --> RS[RESEARCH.md]
    TR --> RS
  end
  subgraph 技能["Skill 包 game-ai-behavior-tree-llm"]
    S0[SKILL.md] --> S1[references: bt-core / llm-tree-compiler / decision-model / ai-town-integration]
    S0 --> S2[scripts: bt_runtime.py / validate_bt.py / selftest.py]
    S0 --> S3[templates: bt_schema.json / example_tree.json / tool_catalog.json]
    S0 --> S4[examples: combat-ai.ts / prompt-to-tree.md]
  end
  RS --> 技能
  技能 --> CR[Council: 3 模型 R1→修复→R2 + 对抗评审]
  CR --> VAULT[AgentSkillsVault SKILL/game-dev/tier0]
  VAULT --> SYNC[build-manifest → sync-skills → verify-install]
  subgraph 内容["课件与口播片"]
    PPT[ppt/deck.json + theme.json → deck.pptx + preview]
    RL[reel/narration.json → TTS → timeline → index.html → frames → final.mp4]
  end
  RS --> 内容
  subgraph 演示["可交互产物"]
    DEMO[demo/index.html: AI 小镇 8 馆主 + BT Runtime + LLM 编译器 + Jev 决策节点]
    WB[workbench/index.html: Spec 架构 / 依赖 / 进度 / 任务]
  end
  技能 --> DEMO
  RS --> DEMO
```

**三层运行时**（demo 与 skill 共享同一套语义）：

```text
慢层  LLM Planner / 树编译器  : 自然语言 + 工具目录 → BT JSON（深度/节点数校验；失败回退旧树）
结构层 Behavior Tree Runtime : RepeatForever / Sequence / Selector / Decorator / Condition / Action
                              tick 脉冲驱动；Running 跨 tick 保留子节点索引；黑板 Blackboard 共享状态
快层  DecisionModel (Jev式)  : Noul(是否) / Choice(择一) / Score(打分) → 写回黑板 store_as
```

## 2. 目录结构

```text
behavior-tree-llm-BV18BFKzDETh/
├── source/                      原片、元数据、逐字稿
├── docs/
│   ├── PROMPT_PRO.md            prompt-pro 改写提纲 + 执行对齐
│   ├── RESEARCH.md              视频拆解 + 外部调研 + 综合判断
│   ├── SPEC_TRACKER.md          进度表 / 依赖图 / session 计划 / 阻塞
│   ├── ACCEPTANCE.md            验收证据
│   ├── spec/{spec,plan,tasks}.md
│   ├── reviews/                 Council R1/R2、Adversarial、汇总
│   ├── handoff/{PRODUCT_MANUAL,TECHNICAL_MANUAL}.md + ROLES/
│   └── screenshots/             Playwright 截图
├── skill/game-ai-behavior-tree-llm/   技能源（含 scripts / references / templates / examples）
├── ppt/                         deck.json / theme.json / deck.pptx / preview/
├── reel/                        narration.json / timeline.json / index.html / frames / out/final.mp4
├── demo/index.html              单文件 AI 小镇 demo
├── workbench/index.html         单文件 spec workbench
└── tests/                       Playwright 验收脚本与截图脚本
```

## 3. 行为树最小内核（原片 00:00-02:09）

```ts
enum BTStatus { Success, Failure, Running }
abstract class BTNode { abstract tick(): BTStatus }

// Sequence: 依次 tick；Failure 立即返回 Failure；Running 返回 Running；全 Success 才 Success
// Selector: 依次 tick；Success/Running 立即返回；全 Failure 才 Failure
// Decorator: RepeatForever 永远 Running；Inverter 反转 Success/Failure
// CombatAI: RepeatForever(Sequence(Selector(Inverter(IsLowHealth), FindPlayer), AttackPlayer))
// setInterval(() => root.tick(), 1000)
```

关键语义与坑（详见 `skill/.../references/bt-core.md`）：
- Running 必须保留“当前执行到哪个子节点/哪个 Action”，下一 tick 从断点继续而不是重来。
- Selector 每 tick 重新从第一个子节点评估，才能实现“更高优先级条件成立时抢占”。
- 每 tick 要有最大步数/重入保护，避免恶意/错误树导致死循环。
- 条件不应有副作用；副作用放 Action；跨 tick 的动作状态放黑板（如 `_attack_pending`）。

## 4. JSON 树 DSL、工具目录与校验器

- `templates/bt_schema.json`：JSON Schema draft 2020-12，节点类型白名单 `sequence / selector / inverter / repeat_forever / condition / action / noul / choice / score` 以及各字段约束。
- `templates/tool_catalog.json`：Action / Condition / Noul / Choice / Score 工具的 name、kind、description、args 类型与必填项。
- `templates/example_tree.json`：15 节点 CombatAI 扩展树（含 noul / choice / score），最大深度 6/8。
- `scripts/validate_bt.py` 校验：白名单、深度 ≤ 8、节点数 ≤ 64、子节点数 1..16、options 2..12、必填字段、args 类型/未声明参数拒绝/必填参数缺失拒绝、score.threshold ∈ 0..1、拒绝未知字段。
- `scripts/bt_runtime.py` 运行时：节点类、黑板、工具目录注册、热插拔与回滚、轨迹日志、快决策节点执行。
- `scripts/selftest.py`：155 项断言（核心语义、示例树逐 tick 行为、响应式抢占、热插拔/回滚、黑板保留键与 initial_state 语义、异常回滚快照、参数范围、负校验用例与 CLI 退出码）。

**LLM 编译器契约（references/llm-tree-compiler.md）**：
输入 = 工具目录 + 自然语言意图 + 当前黑板/记忆摘要；输出 = 仅 JSON 树（去围栏解析 → 校验 → 失败附错误修复 1 次 → 再失败保留旧树回退）；安全边界 = 工具白名单、节点/深度上限、不可输出脚本/表达式、prompt injection 防护；热插拔保留黑板但清理瞬态动作键。

**Jev 式决策节点**：
- `noul`：是/否 → Success/Failure，并可写布尔到 `store_as`。
- `choice`：从 options 选一项，选中项写 `store_as`；选项不在 options 则 Failure。
- `score`：给 options 打分，最高分项/分数表写黑板，最高分 ≥ threshold 才 Success。
- 快慢分层：快路径同步规则/DecisionModel 只用于低频判定节点（外部调用需异步 + 超时 + 确定性回退），慢路径 LLM 只在目标变化/连续失败/新指令时触发。

## 5. Single HTML demo（demo/index.html）

- 完全自包含：内联 CSS/JS（约 150KB），不依赖 CDN/外链图片；`file://` 可打开。
- 8 位关都道馆馆主：小刚（岩石·尼比）、小霞（水·华蓝）、马志士（电·枯叶）、莉佳（草·玉虹）、阿桔（毒·浅红）、娜姿（超能·金黄）、夏伯（火·红莲）、坂木（地面·常青）。
- 组件：AI 小镇地图与馆主 token、馆主列表、黑板面板、行为树 SVG 实时高亮、执行日志、Jev 决策卡、LLM 编译器输入区（预置示例 + 生成/校验/挂载 + JSON 查看）、事件按钮（玩家靠近/挑战/低血/天气/徽章）、Tick 控制（播放/暂停/单步/倍速/重置）。
- 调试接口：`window.__btDemo`（存在时用于 Playwright 断言：getState / generate / tick / setLeader / reset）。
- 默认离线规则编译器（关键词 + 模板 + 评分生成合法树）；可选真 LLM endpoint（页面设置，Key 仅内存不落盘；仅允许 https://（localhost/127.0.0.1 例外），非本地 http:// 被拒绝以防明文传输；直连失败回退离线）。Jev 卡片里的延迟数字是前端模拟值，页面标注“模拟”，不是真实测速。

## 6. 复现命令

```powershell
# 0) 源与转写（本项目已做；重新取源需 yt-dlp + faster-whisper）
# 1) Skill 自测与评分
cd skill\game-ai-behavior-tree-llm
python scripts\selftest.py
python scripts\validate_bt.py templates\example_tree.json
python "$env:YH_KB_SKILLS\docs\skill-capacity-audit\score_skills.py" --root .. --out ..\..\.score_tmp --date 2026-12-17

# 2) 口播片流水线（已有 narration.json / transcript_clean.txt 时可从 tts 起跑）
$env:PYTHONUTF8=1
python "$env:APPDATA\..\Roaming\Cindy\codex-home\skills\xdt-agents\video-to-deck-reel\scripts\pipeline.py" . --only tts,timeline,frames,video,deck,verify
# 或已有帧时：
python "...\video-to-deck-reel\scripts\pipeline.py" . --only video,verify

# 3) Demo + Workbench 验收
python tests\verify_all.py
```

## 7. 验收与评审

- 验收命令和实际输出统一记录在 `docs/ACCEPTANCE.md`。
- 评审记录：`docs/reviews/`；3 个不同模型独立评审两轮，达到一致 HIGH；另有不同模型的对抗评审。
- 容量分（AgentSkillsVault 的 `score_skills.py`）：`A 3.0 / B 2.0 / C 2.0 / D 2.0 / E 1.0 = 10.0` → 放 `SKILL/game-dev/tier0/`。

## 8. 已知限制与扩展点

- demo 的 LLM 编译器默认是离线规则版，生成树受内置模板约束，不等价于真实 LLM 上限。
- Jev 延迟/费用是公开报道数字（非实测），接入真实 Jev / Spring AI 需要服务端和 API key。
- 行为树内核是教学级实现；真实游戏需接引擎（Unreal Behavior Tree / BehaviorTree.CPP）与导航/动画系统。
- 口播片为 1920×1080、30fps、244.37s；画面为 canvas 程序化动效，不含真人素材。
- 本机无 PowerPoint / LibreOffice，PPT 预览为 pptx 几何生成的 HTML 截图。
