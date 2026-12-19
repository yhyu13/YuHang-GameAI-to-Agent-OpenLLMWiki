# RESEARCH · 游戏 AI 行为树 × LLM / 决策模型

采集日期：2026-12-17。视频来源：Bilibili BV18BFKzDETh（《游戏AI行为树（Behavior Tree）：代码实战》，UP 主：索拉斯的熔炉，156.5 秒，5169 播放，https://www.bilibili.com/video/BV18BFKzDETh ）。上期：BV1wN6cBgEJn。

## 1. 原片内容拆解（带时间码）

原片是一段 2 分 36 秒的 TypeScript 行为树代码实战，未发布字幕轨，本项目的逐字稿来自 faster-whisper small 转写（`source/transcript/transcript_raw.txt`），整理版在 `source/transcript/transcript_clean.txt`。

| 时间 | 内容 | 工程要点 |
|---|---|---|
| 00:00-00:21 | 定义 `BTStatus` 枚举：`Success` / `Failure` / `Running` | `Running` 让异步动作跨多个 Tick，不阻塞树 |
| 00:21-00:33 | 抽象基类 `BTNode` + 抽象 `Tick()` | Tick 是驱动整棵树的唯一动力源 |
| 00:33-00:49 | `Sequence` 顺序器（逻辑与） | 子节点依次执行；失败立即中断；全部成功才成功 |
| 00:49-00:59 | `Selector` 选择器（逻辑或 / 优先级） | 任一子节点成功或 Running 即停止遍历并上报 |
| 00:59-01:11 | `Condition` / `Action` 叶子节点 | Condition 返回布尔映射 Succ/Fail；Action 可返回 Running |
| 01:11-01:25 | 装饰器 `BTDecorator`：`RepeatForever`、`Inverter` | RepeatForever 始终返回 Running；Inverter 互换 Success/Failure |
| 01:25-01:52 | `CombatAI` 实战树 | RepeatForever(Sequence(Selector(Inverter(IsLowHealth), FindPlayer), AttackPlayer)) |
| 01:52-02:09 | `setInterval` 每秒触发一次 `Tick` | 外部脉冲驱动整棵树 |
| 02:09-02:36 | 收束观点 | 引擎有可视化编辑器，但理解 Tick/脉冲本质仍重要 |

**原片的最小可用模型**

```ts
enum BTStatus { Success, Failure, Running }
abstract class BTNode { abstract tick(): BTStatus }
// Sequence: 全部 Success 才 Success；遇 Failure 返回 Failure；遇 Running 返回 Running
// Selector: 遇 Success 或 Running 即返回；全 Failure 才 Failure
// Decorator: RepeatForever -> 总是 Running；Inverter -> Success <-> Failure
```

## 2. 外部检索：行为树与 LLM / 决策模型的结合

| 方向 | 来源（获取日期 2026-12-17） | 关键结论 |
|---|---|---|
| 类型安全决策模型 Jev | https://www.nvidia.com/en-us/glossary/jev/ ；https://aisprint.com/blog/jev-guide ；Spring AI 2.1 集成（Turing Complete 媒体报道，https://www.turingcomplete.co.kr/news/articleView.html?idxno=19105） | Jev 面向"决策而非字符串"：三种原语 `Choice`（多选一）、`Noul`（是/否）、`Score`（评分）。媒体/博客转述的参考数字：单次决策延迟约 275–310ms（不同长度查询的测量区间，不是通用常数）；Spring AI 2.1 的 `DecisionModel` 示例为 14 问筛选、只挑 3 家候选，该示例单次成本约 $0.000043。两项均非本项目实测 |
| LLM 生成行为树（PORTAL） | arXiv:2503.13356（"PORTAL: Generation and Evaluation of Behavior Trees with Language Models"，项目页 https://portalsite.pages.dev/ ） | 把行为树写成 DSL，让 LLM 做 "BT architect" 生成树；节点分纯规则节点与神经节点；人工评分用于验证生成树质量 |
| LLM 生成行为树（Text2BT） | CoG 2026（https://arxiv.org/html/2604.16222v1 ） | 面向 3D 虚拟角色的行为树生成框架，LLM agent 对话 → 生成 BT； "BT for LLM" 综述见 arXiv:2505.14738 |
| HTN + BT 混合 | AIIDE 2018（https://doi.org/10.1609/aiide.v14i1.13022 ） | 两种规划范式融合，HTN 宏观规划 + BT 反应式执行，十年研究证明结构化"计划层 + 执行层"可行 |
| AI 小镇（Generative Agents） | arXiv:2304.03442；项目 https://github.com/joonspk-research/generative_agents ；AI Town 重实现 https://github.com/a16z-infra/ai-town | 智能体架构：memory stream → retrieval → reflection → planning；24 个角色在小镇中社交、白日行；应用需日志记录与可复现性 |
| 引擎侧行为树实现 | Unreal 文档 `Behavior Tree Quick Start` / `Composite Nodes` / `Decorators`；https://blog.christianperez.dev/unreal-engine-behavior-tree/ | 引擎版 BT 含 Blackboard、Decorator、Service、Observer Aborts；树的实时状态可在 Blueprint 调试器观察；UE5.3 Python API 的 SKEL_BT 等类型 |
| 工程注意事项 | py_trees_ros 教程 https://py-trees-ros.readthedocs.io/en/devel/tutorials.html | 装饰器在 `tick` 内反复启动子节点来消费 Running；Running 语义要按节点实现约定；树形动作通常要求排他（exclusive） |

## 3. 综合判断：行为树缺什么，LLM / Jev 补什么

**行为树的长处**：确定、可检查、可打断、每帧可重评估、节点语义清晰（Sequence/Selector/Decorator），适合实时闭环执行。

**行为树缺的**：
1. **创作成本**：每个条件/动作/分支都要人写，NPC 变多后维护困难。
2. **开放世界语义**：规则只认预先定义好的 Condition；面对自然语言指令、新物体新环境容易失灵。
3. **长程规划与记忆**：BT 只回答"当前 tick 做什么"，不擅长多步目标拆解、跨场景记忆与反思。
4. **动态优先级**：静态树难以表达随局势变化而漂移的优先级（Utility 评分可缓解，但仍需人工写权重）。
5. **故障恢复 / 自修正**：树运行失败后往往直接回退到 fallback，缺少"为什么失败、换一棵树"的推理层。

**LLM 补什么（慢思考）**：
- **离线编译**：给 LLM 一份工具目录（Action / Condition 的 JSON Schema 与前置条件），让它输出行为树 DSL/JSON，再经 Schema 校验、节点数/深度上限、工具白名单后热插拔到 NPC。
- **运行时重规划**：检测到失败/目标变化时，触发 LLM 生成子树或替换某分支；用与 PORTAL / Text2BT 类似的 "BT 描述语言 + 结构校验" 约束输出。
- **记忆与反思**：AI 小镇的 memory stream / reflection 思路，让 NPC 记住互动并影响下一次生成出的行为树。
- **自然语言条件**：LLM 把 "如果玩家拿着宝可梦徽章且火系馆主心情不好" 翻译成可执行 Condition 或评分。

**Jev 类 DecisionModel 补什么（快判断）**：
- 不是把所有判断都交给大模型；热路径的低延迟单步决策用 Jev 的原语：`Noul`（是否触发逃跑/受击）、`Choice`（选择器优先级、选哪招）、`Score`（威胁度/好感度打分）。
- 275-310ms 仍是异步预算，不能替代每帧 Tick；用于 Tick 内每隔若干帧的低频评估节点，或异步 Action 的决策回调。
- 用类型化枚举替代自由文本，消除解析失败和幻觉；DecisionModel 的 API 让 BT 的 Condition / Selector / Utility 节点可以接模型。

**建议的分层结构（本项目 demo 落地）**：

```
玩家/世界事件 → 感知黑板(Blackboard)
                 ├─ 快路径：规则 / Jev 式 Choice·Noul·Score（Selector 优先级、Condition、Utility）
                 ├─ 结构层：BT Runtime（Sequence / Selector / Decorator / Running / 中断）
                 └─ 慢路径：LLM Planner（目标拆解、生成 BT JSON、失败后重规划、记忆反思）
工具目录（Action/Condition Schema，白名单）→ LLM 编译器 → 校验器 → 热替换子树 → Tick 执行 → 日志/反思
```

## 4. 对 demo 的映射：AI 小镇 × 宝可梦道馆

- 场景：关都风味 AI 小镇，8 位道馆馆主（小刚、小霞、马志士、莉佳、阿桔、娜姿、夏伯、坂木）各有性格、馆系、目标与行为树。
- 每位馆主 = Blackboard + BT Runtime（由 LLM 编译器根据"工具目录"生成树 JSON）+ 可选的 Jev 式决策节点（Choice / Noul / Score）。
- 交互：选择馆主 → 输入自然语言指令（如"有人挑战道馆，优先用相克招式，血量低时换人"）→ 点击"生成行为树" → 校验通过后热挂载 → 点击 Tick/自动运行 → 画布可视化树、当前 Running/Active 节点、黑板状态、执行日志变化 → 触发"失败/环境改变" → 重新规划。
- 无外部依赖：LLM 编译器内置可预测的本地规则编译器（关键词 + 工具目录 + 评分），并可切到真 LLM endpoint；单 HTML 文件可离线打开。

## 5. 证据边界

- 原片只有 156.5 秒，重点在最小 BT 内核，不包含 LLM 集成；LLM/Jev 结合属于本项目延伸调研，不冒充原片内容。
- Jev 的性能/价格数字来自媒体文章与博客转述，并非本项目实测。
- 论文细节只作为设计参考，demo 中的"LLM 编译器"离线实现是规则编译器，不代表论文算法。
