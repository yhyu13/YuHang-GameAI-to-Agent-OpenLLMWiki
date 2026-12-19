# BV18BFKzDETh 视频笔记：游戏 AI 行为树（Behavior Tree）代码实战

- 平台：Bilibili
- 标题：游戏AI行为树（Behavior Tree）：代码实战
- UP 主：索拉斯的熔炉
- 时长：156.5 秒（852×480，无字幕轨；逐字稿由 faster-whisper small 转写 68 段）
- 链接：https://www.bilibili.com/video/BV18BFKzDETh
- 上期：https://www.bilibili.com/video/BV1wN6cBgEJn
- 记录日期：2026-12-17

## 逐字稿要点（带时间码）

- 00:00-00:21 先定义 BTStatus 枚举：Success / Failure / Running。Success 与 Failure 是逻辑终点；Running 允许异步动作跨多个 Tick 执行而不中断逻辑。
- 00:21-00:33 所有节点继承抽象基类 BTNode，只定义抽象 tick()；逻辑判断和动作执行都封装在各节点的 Tick 里，Tick 是驱动整棵树运转的唯一动力源。
- 00:33-00:49 Sequence 顺序器实现逻辑与：按顺序执行子节点，当前节点成功才继续，一旦失败立即中断。
- 00:49-00:59 Selector 选择器对应逻辑或：只要有一个子节点返回成功或运行中，就停止遍历并向上反馈，适合有优先级的可选行为。
- 00:59-01:11 Condition 节点接受返回布尔值的函数并映射为成功/失败；Action 节点执行预设函数，其返回值可根据任务进度动态反馈（Success/Failure/Running）。
- 01:11-01:25 装饰器 BTDecorator 包装单个子节点修改行为：RepeatForever 无视子节点结果始终返回 Running；Inverter 对调 Success 与 Failure 以提高条件复用性。
- 01:25-01:52 CombatAI 实战树：RepeatForever 开启，内部嵌套任务序列；序列第一步是 Selector，先通过 Inverter 检查血量是否偏低（随机概率模拟不确定判定），再 FindPlayer；判定通过或 FindPlayer 成功则触发 AttackPlayer。
- 01:52-02:09 通过 setInterval 每秒手动触发一次心跳，行为树持续驱动 AI 状态自减与行为更新。
- 02:09-02:36 引擎已有成熟可视化编辑器，但讲者强调理解底层运作原理和脉冲驱动的本质，才能构建复杂而稳定的电子生命。

## 由本片延伸出的工程实践（本仓库 projects/ 下）

- 我们据原片做成了 behavior-tree-llm-BV18BFKzDETh 项目：tier0 skill game-ai-behavior-tree-llm、14 页 PPT、244 秒 Edge-TTS 口播片、AI 小镇×宝可梦馆主 single HTML demo、spec workbench、评审记录与验收。
- 原片只讲最小行为树内核，不包含任何 LLM/Jev 内容；后者是项目延伸设计与外部调研，不能误记成原片观点。
- 最小树形：RepeatForever(Sequence(Selector(Inverter(IsLowHealth), FindPlayer), AttackPlayer))，每秒 tick 一次。
