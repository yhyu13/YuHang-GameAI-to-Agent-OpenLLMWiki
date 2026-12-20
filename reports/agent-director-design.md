# Agent Director 设计：长任务 Agent 的节奏与预算治理层

日期：2026-12-20 · 对应 HANDOFF 第 3 项（Agent Director 设计） · 关联：[[entity/ai-director]]、[[entity/needs-and-schedules]]、[[entity/storylets]]、[[synthesis/perception-blackboard-pacing]]

> 证据级别：**设计推演（high-inference）+ 确定性模拟实测**。可运行参考实现在 `projects/agent-bt-loop-demo/director/director_demo.py`（12/12 checks PASS，exit 0，回放 `replay-sample.jsonl` 72 行）。L4D AI Director / Drama Manager / Storylets 的原始机制引用为检索摘要级（见 `raw/documents/2026-12-19-traditional-game-ai-sources.md` E1–E3、D1）；**尚未做真实 LLM 任务上的受控 benchmark**（HANDOFF 第 1 项）。

## 0. 结论先行

1. **Director 是独立于 Planner / Executor / Evaluator 的第四层：确定性的元控制层**。它只回答"花多少、多快、何时换策略、何时停、何时问用户"，不写行为树节点、不改工具参数、不替代验收。
2. **Director 自身不调用 LLM**。每 tick 只做 O(1) 指标更新与规则匹配（微秒到毫秒级）；LLM 只在收到 `reflect`（一次受限反思）或 `switch_strategy`（带约束 replan）指令后，由 Planner/Executor 调用。
3. **调节动作只有 7 个**：`compress_context`、`degrade_resources`、`restore_resources`、`reflect`、`switch_strategy`、`pause_escalate`、`abort`。每个动作有触发条件、参数、守卫（冷却/每回合上限）、恢复条件与可测 outcome。
4. **所有阈值都带滞回**：进入/退出双阈值 + EWMA 平滑 + N-of-M 防抖 + 驻留（dwell）+ 动作冷却 + 每 tick 至多 1 个动作（优先级 100 > 70 > 65 > 60 > 50 > 40）。防抖不是锦上添花：它区分"瞬时抖动"与"持续压力"，是 Director 不抖动（thrash）的核心。
5. **升级给用户必须带结构化 packet**：卡在哪（错误签名）、花了多少（tick/token/预算比）、试过什么（tried 列表）、可选什么（options）、保留了什么（黑板快照/部分成果）。"同一错误签名在切换策略后仍失败 2 次"是本文定义的硬停止条件。
6. **审计流是独立 JSONL 事件流**（`schema: agent-director/v1`）：`policy → observation → level → outcome → directive → applied → result`。同 `policy_version` + 同观测序列 ⇒ 同指令序列（demo 已验证两次运行 72 条事件完全一致）。审计流不塞进 LLM 上下文。
7. **与现有 BT/AgentLoop 的集成是"外挂适配器"**：在 `runtime.tick()` 返回后组 observation，下一 tick 前应用 directive；`switch_strategy` 复用现有 `pending_replan` + `hot_swap` 流程，`pause_escalate` 中断循环并保留黑板快照。Director 可配置为关闭（默认 pass-through）。
8. **模拟实测**：32 个 tick 的长任务里，Director 发出 11 条指令（压缩上下文 4、降级 1、恢复 1、反思 2、换策略 2、升级 1），强度等级 `0→1→2→1→2→3→4`，最终在预算只用 36.5% 时因外部阻塞（`auth_required:api_x` 换策略后仍失败）主动升级，而不是烧到上限。

---

## 1. 原语映射：搬什么、不搬什么

| 游戏原语 | 原始机制 | 映射到 Agent Director | 证据级别 |
| --- | --- | --- | --- |
| Left 4 Dead AI Director（E1） | 持续观测玩家体验曲线，动态调事件密度/资源/难度 | 观测 token 预测、失败温度、上下文填充、延迟、滞止；输出强度等级与调节动作 | 检索摘要级 + 映射推演 |
| Drama Manager（E2） | 规划/搜索调整戏剧弧线 | 只在 `reflect` / `switch_strategy` 时做有限搜索（一次反思、一次带约束 replan），不做每 tick 搜索 | 检索摘要级 + 推演 |
| Needs & Schedules（D1） | 需求随行动衰减/回升，作息注入节奏，紧急事件抢占 | 4 个持续"需求压力"（上下文卫生/预算健康/一致性/速度）+ 每 tick 轻量自检 + 事件触发；紧急事件（测试失败、异常、用户中断）立即重评估 | 检索摘要级 + 推演 |
| Storylets / QBN（E3） | 状态 quality 决定可用片段，片段 = 前置条件 + 效果 | `policy storylet`：每条规则是带 precondition / params / effect / cap 的预写片段；LLM 只起草反思文本与 replan 方案，经审核后才进片段库 | 检索摘要级 + 推演 |
| Blackboard（F1/F2） | 共享键值状态，快照与回滚 | Director 读黑板保留键 + 运行时事件；`compress_context` 必须保留 pinned keys，升级时带黑板快照 ID | 本地实体卡 + demo |
| Perception（F1） | 刺激归一、来源/时效/置信度 | 工具输出/评估结果归一为带 `error_signature`、时序与来源的 observation | 本地实体卡 + 推演 |

**不照搬的部分**

- **隐藏式动态难度**：L4D 的隐性调节是为了体验；Agent 的降级/压缩必须显式写进审计流，并在最终报告里向用户披露。
- **戏剧性高潮曲线**：游戏追求张弛，Agent 长任务追求稳定收束与可预期成本；Director 只压峰（保底），不制造峰。
- **每帧（每 tick）全量重算**：Agent tick 粒度粗、工具慢；只在 tick 结束与阶段边界采样，用滑动窗口/EWMA，不做昂贵全局搜索。
- **无界内容片段**：Storylets 的"支线爆炸"风险映射为硬上限：每故障回合 1 次反思、每签名 1 次换策略、整轮 1 次升级。

---

## 2. 职责边界：Director vs Planner vs Executor vs Evaluator

| 角色 | 回答的问题 | 典型产出 | 拥有 | 禁止 |
| --- | --- | --- | --- | --- |
| **Planner（LLM）** | 做什么、怎么做？ | 计划 JSON（BT spec）、replan 方案、反思路线 | 目标分解、假设与替代方案、计划版本号 | 决定预算/降级/是否放弃；绕过验收标准 |
| **Executor（AgentLoop + BT Runtime）** | 现在执行哪一步？ | 每 tick 的节点状态、工具调用、重试、快照/回滚、hot-swap | 节点选择与自内重试（在给定预算内）、状态回滚 | 自行改写预算上限；自行降低验收口径；自行隐藏失败 |
| **Evaluator（测试/验证器/评审）** | 做成了吗？ | `eval_result`（pass/fail、评分、缺陷列表） | 验收标准与判定，标准在任务开始后不可被运行时修改 | 被 Director 或 Planner 影响判定 |
| **Director（本题）** | 花多少？多快？何时换？何时停？何时问用户？ | 调节指令（directive）+ 强度等级 + 升级 packet + 审计事件 | 节奏与预算治理：压缩、降级/恢复、触发反思、触发带约束换策略、暂停升级/中止 | 写树节点/工具参数；改验收标准；每 tick 调 LLM；覆盖用户中断或安全门 |

一句话边界：**Planner 决定"方向"，Executor 决定"下一步动作"，Evaluator 决定"对不对"，Director 决定"这个任务还能以什么节奏与代价继续"**。

四条不可越界的契约：

1. **硬优先级**：安全门 / 用户中断 > Director 全部规则 > Planner 计划。Director 的任何 directive 都不能延迟或否决中断。
2. **单向数据流**：Executor/Evaluator 上报事件 → Director 产出指令 → Executor 应用。Director 不直接调用工具、不改黑板业务键（只通过 directive 让 Executor 改）。
3. **可解释指令**：每条 directive 必带 `rule_id`、`evidence`（触发时指标快照）、`params`、`priority`、`ttl_ticks`。
4. **默认关闭**：Director 未启用时，AgentLoop 行为与现在完全一致（零侵入）。

```mermaid
sequenceDiagram
    participant AL as AgentLoop + BT Runtime (Executor)
    participant EV as Evaluator
    participant DR as Director (确定性规则, 无 LLM)
    participant PL as Planner (LLM)
    loop 每个 tick / 阶段
        AL->>AL: runtime.tick() 执行节点、重试、回滚
        AL->>EV: 产出物 + 证据
        EV-->>AL: eval_result(pass/fail, score, defects)
        AL->>DR: observation(tick_end, usage, errors, context_fill, latency)
        DR->>DR: 更新 EWMA/窗口 -> 强度等级 -> 选至多 1 条规则
        DR-->>AL: directive(action, params, reason, rule_id)
        opt switch_strategy
            AL->>PL: replan(constraint=avoid_signature)
            PL-->>AL: new plan JSON -> compile -> hot_swap
        end
        opt pause_escalate
            AL-->>AL: 停止循环, 输出 escalation packet + 黑板快照
        end
    end
```

---

## 3. 可解释算法

### 3.1 状态指标（每个 tick 由 observation 计算，全部可复算）

| 指标 | 定义 / 公式 | 默认阈值（demo 值） | 用途 |
| --- | --- | --- | --- |
| `budget_used_ratio` | `tokens_used / token_limit` | 硬上限 `0.95` | 兜底中止/升级 |
| `burn_rate_ewma` | EWMA(`tokens_delta`, α=0.40) | — | 预测未来消耗 |
| `forecast_pressure` | `(tokens_used + burn_rate_ewma × remaining_ticks) / token_limit` | 进入 `1.00`（2 连击防抖）、预警 `0.95`、退出 `0.85` | 在花爆之前降级 |
| `steps` | `tick / max_ticks` | `tick ≥ max_ticks` 硬停 | 步数预算 |
| `retry_rate` | 最近 8 个 tick 的 `Σfailures / Σattempts` | 观测项（进入失败温度样本） | 识别工具抖动 |
| `failure_temperature` | EWMA(`failures/attempts` 或 1.0, α=0.35) | 注意 `0.35`、压力 `0.55`、退出 `0.30` | 全局"失败温度" |
| `context_fill` | `context_tokens / context_limit` | 进入 `0.80`、目标 `0.42`、平静 `0.72` | 上下文卫生 |
| `latency_ratio` | EWMA(`latency_ms`, α=0.40) / `SLO=1200ms` | 注意 `1.25`、进入 `1.50`（2 连击）、退出 `1.15` | 慢工具/慢模型识别 |
| `stagnation_ticks` | 距上次 `progress=True` 的 tick 数 | 与失败温度共同触发危机：≥5 且温度 ≥0.55 | 滞止检测 |
| `consecutive_failures` | 连续无进展失败 tick 数 | ≥2 反思、≥3 换策略、≥6 升级 | 连续失败阶梯 |
| `error_signature` 回合状态 | `episode_failures` / `switches_for_signature` / `post_switch_failures` | 每签名换策略 ≤1；换后同签名再失败 ≥2 升级 | 区分"方法错"与"外部阻塞" |

设计要点：

- **用预测而不是已消耗做早期决策**：`forecast_pressure ≥ 1.0` 在 token 才用 17.7% 时就触发降级（demo tick 12），而不是等到 `used/limit ≥ 0.9` 才反应。
- **失败温度是连续量而不是布尔**：一次失败后自然衰减；连续失败才越过 0.55 进入压力档，避免单次网络抖动升级。
- **错误签名归一化**：`web_403:source_b`、`auth_required:api_x` 这类短签名（类别 + 对象），不含原始报错正文，既可用于去重/守卫，也避免把敏感输出写进审计流。

### 3.2 Needs & Schedules 映射：把"需求"做成持续衰减的压力

| Need（需求） | 压力值 | 满足/回落方式 |
| --- | --- | --- |
| 上下文卫生 | `context_fill` | `compress_context` 压到 `0.42` |
| 预算健康 | `forecast_pressure` | `degrade_resources` 降 burn 与延迟，连续 3 次检查 ≤0.85 后 `restore_resources` |
| 一致性（coherence） | `failure_temperature` / `stagnation_ticks` | `reflect` → `switch_strategy` 后恢复 progress |
| 速度 | `latency_ratio` | 降级关闭慢工具/切 economy 档，连续 3 次检查 ≤1.15 后恢复 |

- **Schedule（作息）**：每 tick 末尾固定轻量检查（`heartbeat`，O(1) 规则匹配）；阶段边界额外做一次完整快照；事件驱动（`eval_result=fail`、`tick_exception`、`retry_exhausted`、用户中断）立即重评估——不是固定 cron。
- **抢占**：用户中断/安全门不进 Director 队列，直接抢占循环（优先级高于 Director 的 100）。

### 3.3 强度状态机（5 档，滞回 + 每 tick 最多升 1 档）

| 档位 | 进入条件（任一） | 允许的调节 | 退出条件 |
| --- | --- | --- | --- |
| **0 CALM** | 无 | 无 | — |
| **1 CAUTION** | `context_fill ≥ 0.80`；`forecast_pressure ≥ 0.95`；`latency_ratio ≥ 1.25`；`failure_temperature ≥ 0.35` | `compress_context`（50）；`degrade_resources` 的前置信号 | 连续 `down_dwell=2` 次满足 calm 条件（`context_fill<0.72`、`failure_temperature<0.30`、无 budget/latency 信号、`stagnation<2`、`forecast<0.85`、`latency_ratio<1.15`）→ 降 1 档 |
| **2 PRESSURE** | `failure_temperature ≥ 0.55`；预算/延迟信号锁存；`stagnation ≥ 4` 且温度 ≥0.35 | `reflect`（60）；`degrade_resources`（65） | 同上，逐档下降 |
| **3 CRISIS** | `consecutive_failures ≥ 3` 且本回合已反思；或 `stagnation ≥ 5` 且温度 ≥0.55 | `switch_strategy`（70，需先 `reflect` 且该签名未换过） | 同上，逐档下降 |
| **4 STOP** | 换策略后同签名仍失败 ≥2；连续失败 ≥6；`budget_used_ratio ≥ 0.95`；`tick ≥ max_ticks` | `pause_escalate`（100，终态，等待用户裁决） | 仅用户恢复/新任务 |

### 3.4 调节动作手册

| 动作 | 触发 | 参数 | 守卫（上限） | Executor 落点 | 恢复 / outcome 判据 |
| --- | --- | --- | --- | --- | --- |
| `compress_context` | `context_fill ≥ 0.80` 且 level ≥ 1 | `target_fill=0.42`、`keep_last_observations=4`、`preserve_pinned_keys=[goal, plan_version, acceptance, open_questions]` | 冷却 3 tick | 摘要旧观察 + 先存黑板快照；pinned 键原样保留 | 2 tick 后 `context_fill < 0.80` ⇒ effective |
| `degrade_resources` | 预算或延迟信号锁存 | `model_tier=economy`、`disable_tools=[optional.web_search]`、`max_tokens_per_tick` | 同时只降一次；冷却 3 tick | 资源策略对象：Planner/工具层按策略调用；可选慢工具禁用；sim 中 burn/延迟 ×0.5 | 4 tick 后 burn ≤ 0.72×基线或 `latency_ratio ≤ 1.15` ⇒ effective |
| `restore_resources` | 已降级且连续 `restore_dwell=3` 次检查无信号 | `model_tier=standard`、`enable_tools=[optional.web_search]` | 仅当已降级 | 恢复原资源策略，并在最终报告披露曾降级 | 2 tick 后 `forecast<1.0` 且 `latency_ratio<1.5` ⇒ effective |
| `reflect` | level ≥ 2 且 `consecutive_failures ≥ 2` | `scope=last_failures`、`output_to=blackboard.reflection`、`max_tokens=400` | 每故障回合 ≤1 次；冷却 3 tick | Executor 做一次低成本 LLM/规则反思，写黑板，不直接改树 | 2 tick 内是否引出 `switch_strategy` |
| `switch_strategy` | level ≥ 3、`episode_failures ≥ 3`、已反思 | `avoid_signature`、`avoid_tool`、`require=new_approach_that_avoids_failed_tool_or_source` | 每签名 ≤1 次；冷却 4 tick；必须先反思 | Planner 在约束下 replan → compile → `hot_swap` | 2 tick 内是否出现 progress；无 progress ⇒ ineffective（下次触发升级） |
| `pause_escalate` | 同签名换后失败 ≥2；连续失败 ≥6；预算 ≥0.95；步数满 | `mode=pause_and_ask`、`reason_code` + `escalation` packet | 终态，每轮 ≤1 | 中断循环，状态 `ESCALATED`，保留黑板快照与部分成果，向用户提结构化问题 | 由用户选择 option 后恢复/终止 |
| `abort` | 无人值守模式下预算硬上限/步数上限且不允许提问 | `reason_code`、`preserve` | 终态 | 干净退出并交付部分成果与账单 | — |

### 3.5 阈值、滞回、防抖与停止条件（反抖动是核心）

1. **双阈值滞回**：预算信号 `forecast ≥ 1.00` 进入、锁存直到 `≤ 0.85` 才清除；延迟信号 `≥ 1.50` 进入、`≤ 1.15` 清除；上下文 `0.80` 进入、目标压到 `0.42`、`0.72` 以下才算 calm。阈值之间留带宽，防止指标在边界来回触发。
2. **N-of-M 防抖**：预算与延迟这类噪声大的信号必须**连续 2 次**越线才置位（demo tick 11 的 `forecast_pressure=0.921`、tick 12 才 1.02；延迟 tick 11 首次越线、tick 12 第二连击才置位）。
3. **EWMA 平滑**：失败温度 α=0.35、burn α=0.40、延迟 α=0.40；单 tick 尖峰不足以升级。
4. **驻留（dwell）**：降档需要连续 `down_dwell=2` 次 calm；恢复资源需要连续 `restore_dwell=3` 次无信号；避免"降级-恢复-再降级"抖动。
5. **动作冷却**：压缩 3、反思 3、换策略 4、降级 3 tick；同一动作在冷却内只记录 `held_rules` 不发指令（真实输出：tick 13/14/16/31 有 held 且无指令）。
6. **每 tick 至多 1 个动作**：按优先级 `100 升级 > 70 换策略 > 65 降级 > 60 反思 > 50 压缩 > 40 恢复` 选第一条**守卫通过**的规则；一次只改一个变量，效果可归因（outcome 才知道是谁起了作用）。
7. **升/降档速率**：每 tick 最多升 1 档；降档要求 calm 驻留。demo 中等级路径：`0→1(t9)→2(t12)→1(t18)→2(t23)→3(t24)→4(t32)`。
8. **硬停止不被任何规则覆盖**：升级规则固定在优先级 100，且判断先于其他规则；用户中断/安全门在 Director 之外，优先级更高。
9. **回合与签名上限**：`reflect` 每失败回合约 1 次；`switch_strategy` 每错误签名 ≤1 次；同签名换后失败累计 ≥2 次即升级——从结构上消除"换策略→再换策略→无限重试"的循环。

### 3.6 Storylets / QBN 映射：指令即预写片段，LLM 只起草不决策

| policy storylet | 前置条件（quality） | 效果 | 上限/收束 |
| --- | --- | --- | --- |
| `context.high_fill` | `context_fill ≥ 0.80` ∧ level ≥ 1 ∧ 冷却已过 | `compress_context` | 冷却 3 tick |
| `resource.latency_slo_breach` / `resource.budget_forecast_overrun` | 信号锁存 ∧ 未降级 | `degrade_resources` | 同时仅 1 次降级 |
| `resource.pressure_cleared` | 已降级 ∧ 连续 3 次无信号 | `restore_resources` | 对应唯一一次降级 |
| `failure.reflect_before_switch` | level ≥ 2 ∧ 连续失败 ≥2 ∧ 本回合未反思 | `reflect` | 1 次/回合 |
| `failure.switch_strategy` | level ≥ 3 ∧ 回合失败 ≥3 ∧ 已反思 ∧ 签名未换过 | `switch_strategy` | 1 次/签名 |
| `blocker.unresolved_after_switch` | 换后同签名失败 ≥2 | `pause_escalate` + packet | 整轮 1 次，终态 |

与 QBN 一样，片段是结构化、预写、可条件解锁的；区别是 Director 的"内容"是治理动作而非叙事文本。LLM 生成的内容（反思结论、replan 策略描述）先落在黑板/计划里，经过评审或结果验证后才候选进入"片段/策略库"，不会在运行时即兴生成一条新规则去执行。

### 3.7 确定性（可回放的前提）

- 给定 `policy_version` + 阈值表 + 观测事件序列，Director 的输出完全确定：无随机数、无墙上时钟、无隐藏状态（所有内部状态字段都在 observation.signals 里可见）。
- 阈值/规则变更必须升 `policy_version`；旧回放用旧版本重放，禁止"同版本行为漂移"。
- demo 实测：两次独立运行 72 条事件逐字段一致（`replay_deterministic` PASS）。

---

## 4. 回放 / 审计事件格式（JSON Lines）

### 4.1 信封（每条一行，字段固定）

| 字段 | 含义 |
| --- | --- |
| `schema` | 固定 `"agent-director/v1"` |
| `run_id` | 一次任务运行 ID（demo：`run-demo-001`） |
| `seq` | 从 1 严格递增的事件序号（用于完整性校验与重放） |
| `tick` | 逻辑时钟（整数 tick），与运行时 tick 对齐；不做墙上时钟，保证确定性 |
| `kind` | `policy` / `level` / `observation` / `directive` / `applied` / `outcome` / `result` |
| `data` | 该类型载荷（见下） |

| kind | 何时产生 | data 关键字段 |
| --- | --- | --- |
| `policy` | 运行开始（tick 0） | `policy_version`、`thresholds`（全部配置的只读快照） |
| `level` | 强度等级变化 | `from`、`to`、`from_name`、`to_name`、`rule_id` |
| `observation` | 每 tick | `phase`、`metrics`（§3.1 全部指标）、`level`、`signals`、`held_rules`（被守卫挡下的规则及原因） |
| `directive` | 每 tick 至多 1 条 | `directive_id`、`action`、`params`、`rule_id`、`reason`、`evidence`、`priority`、`ttl_ticks`；升级时附 `escalation` packet |
| `applied` | Executor 应用后 | `directive_id`、`action`、`applied_by`、`effect`（执行器回执） |
| `outcome` | 指令发出后 N tick（默认 2，降级 4） | `directive_id`、`action`、`verdict`（`effective`/`ineffective`）、`evidence`（前后对比） |
| `result` | 任务结束 | `status`、`ticks`、`level`、`tokens_used`、`token_limit`、`forecast_pressure`、`directive_counts`、`metrics_final` |

同 tick 内的因果顺序：`level` → `observation` → `outcome`（到期评估）→ `directive` → `applied` →（若有）`outcome` 在后续 tick 到达。

### 4.2 真实回放节选（来自 `projects/agent-bt-loop-demo/director/replay-sample.jsonl`，未改字段）

运行开始的策略快照（第 1 行）：

```json
{"data": {"policy_version": "director-v1", "thresholds": {"alpha_burn": 0.4, "alpha_failure": 0.35, "alpha_latency": 0.4, "budget_hard_cap": 0.95, "compress_cooldown": 3, "context_calm": 0.72, "context_enter": 0.8, "context_target": 0.42, "down_dwell": 2, "fail_caution": 0.35, "fail_exit": 0.3, "fail_pressure": 0.55, "forecast_caution": 0.95, "forecast_enter": 1.0, "forecast_exit": 0.85, "latency_caution_ratio": 1.25, "latency_enter_ratio": 1.5, "latency_exit_ratio": 1.15, "latency_slo_ms": 1200.0, "max_switches_per_signature": 1, "reflect_cooldown": 3, "restore_dwell": 3, "retry_window": 8, "signal_debounce": 2, "stagnation_crisis": 5, "switch_cooldown": 4}}, "kind": "policy", "run_id": "run-demo-001", "schema": "agent-director/v1", "seq": 1, "tick": 0}
```

tick 12 观测（seq 18）：`forecast_pressure=1.02`、`latency_ratio=1.81`，仅延迟信号（2 连击）置位：

```json
{"data": {"held_rules": [], "level": 2, "level_name": "PRESSURE", "metrics": {"budget_used_ratio": 0.177, "burn_rate_ewma": 2232.8, "consecutive_failures": 0, "context_fill": 0.645, "failure_temperature": 0.0, "forecast_pressure": 1.02, "latency_ewma_ms": 2172.3, "latency_ratio": 1.81, "retry_rate": 0.0, "stagnation_ticks": 0, "token_limit": 90000.0, "tokens_used": 15900.0}, "phase": "expensive_slow", "signals": {"budget_signal": false, "degraded": false, "latency_signal": true, "reflected_episode": false, "restore_streak": 0}}, "kind": "observation", "run_id": "run-demo-001", "schema": "agent-director/v1", "seq": 18, "tick": 12}
```

tick 12 指令（seq 19）：

```json
{"data": {"action": "degrade_resources", "directive_id": "d-002", "evidence": {"cause": ["latency_slo_breach"], "forecast_enter": 1.0, "forecast_pressure": 1.02, "latency_enter_ratio": 1.5, "latency_ratio": 1.81}, "params": {"disable_tools": ["optional.web_search"], "max_tokens_per_tick": 1200, "model_tier": "economy"}, "priority": 65, "reason": "触发降级：forecast_pressure=1.02，latency_ratio=1.81；切到 economy 档并关闭可选慢工具，可随时由 restore_resources 恢复。", "rule_id": "resource.latency_slo_breach", "ttl_ticks": 1}, "kind": "directive", "run_id": "run-demo-001", "schema": "agent-director/v1", "seq": 19, "tick": 12}
```

tick 16 该指令的 outcome（seq 27，4 tick 后评估，burn 从 2232.8 降到 1420.9）：

```json
{"data": {"action": "degrade_resources", "directive_id": "d-002", "due_tick": 16, "evidence": {"burn_rate_at_issue": 2232.8, "burn_rate_now": 1420.9, "latency_ratio_at_issue": 1.81, "latency_ratio_now": 1.178}, "issued_tick": 12, "rule_id": "resource.latency_slo_breach", "verdict": "effective"}, "kind": "outcome", "run_id": "run-demo-001", "schema": "agent-director/v1", "seq": 27, "tick": 16}
```

两次 `switch_strategy` 的 outcome 对比（tick 26 effective vs tick 32 ineffective）——这是"策略是否奏效、该不该升级"的审计证据：

```json
{"data": {"action": "switch_strategy", "directive_id": "d-007", "due_tick": 26, "evidence": {"issued_tick": 24, "last_progress_tick": 26, "progress_since_issue": true}, "issued_tick": 24, "rule_id": "failure.switch_strategy", "verdict": "effective"}, "kind": "outcome", "run_id": "run-demo-001", "schema": "agent-director/v1", "seq": 53, "tick": 26}
```

```json
{"data": {"action": "switch_strategy", "directive_id": "d-010", "due_tick": 32, "evidence": {"issued_tick": 30, "last_progress_tick": 27, "progress_since_issue": false}, "issued_tick": 30, "rule_id": "failure.switch_strategy", "verdict": "ineffective"}, "kind": "outcome", "run_id": "run-demo-001", "schema": "agent-director/v1", "seq": 68, "tick": 32}
```

tick 32 升级指令（seq 70，`escalation` packet 节选字段）：

```json
{"kind": "directive", "tick": 32, "data": {"directive_id": "d-011", "action": "pause_escalate", "rule_id": "blocker.unresolved_after_switch", "params": {"mode": "pause_and_ask", "reason_code": "blocker_unresolved"}, "escalation": {"reason_code": "blocker_unresolved", "blocker": {"signature": "auth_required:api_x", "failures_in_episode": 5, "failures_after_switch": 2, "switches_tried": 1}, "spent": {"ticks": 32, "tokens_used": 32875.0, "token_limit": 90000.0, "budget_used_ratio": 0.365}, "tried": ["...10 条历史指令（d-001..d-010）..."], "options": [{"id": "provide_access", "label": "补充 auth_required:api_x 所需授权或凭据后继续"}, {"id": "skip_subgoal", "label": "跳过该子目标并在交付中标注未验证"}, {"id": "abort", "label": "终止任务并保留当前部分成果"}], "preserve": {"blackboard_snapshot": "bb-snap-032", "partial_results": true}}}}
```

> 注：上一行为了可读性压缩了 `tried` 数组与字段顺序（标注"..."处为省略）；完整原样行见 `replay-sample.jsonl` 第 70 行（seq 70）。其余 JSON 行均为原样输出。

### 4.3 回放与隐私约定

- **回放器**：读 JSONL → 校验 `seq` 连续 → 用 `policy` 里的 `policy_version` + 阈值重放 `observation` → 断言重算的 `directive` 与记录一致（确定性保证可做 golden test）。
- **审计流与上下文分离**：审计流落独立文件/日志系统，不进入 LLM 上下文（避免审计本身造成上下文膨胀）。
- **不含原始输出**：记录指标、错误签名（归一化）、`directive_id`、`effect` 摘要；不记录完整 prompt、工具原始返回或用户隐私内容；确需引用时用哈希/路径引用。
- **保留**：按项目策略保留 N 天；`result` 行可作为任务账单与最终报告的输入。

---

## 5. 与 BT / AgentLoop 的集成接口

### 5.1 现有运行时事件 → observation 字段映射

| 现有来源（`projects/agent-bt-loop-demo/bt_agent/`） | Director 侧字段 |
| --- | --- |
| `Runtime.tick()` 返回的 `TickResult.status` / `TraceItem` | `progress`（是否推进了验收/进度标记，可由 Evaluator 或节点成功推断）；`phase` |
| `ctx.event("retry_failed_attempt")` / `retry_exhausted` | `attempts`、`failures`、`error_signature`（归一化） |
| `ctx.event("tick_exception")`（含 rolled_back） | `failures`、`error_signature`；属于执行器自身故障 |
| `ctx.pending_replan` / `replan_applied` / `replan_rejected` | `plan_version`（黑板）；`switch_strategy` outcome 关联 |
| `AgentLoop.llm_calls`、`Runtime.replans/rollbacks` | 成本与重规划计数（账单/结果行） |
| LLM 用量回调（tokens in/out） | `tokens_delta`、`tokens_used` |
| 上下文大小探针（估算器） | `context_fill` |
| 工具/节点耗时 | `latency_ms` |
| Evaluator 验收结果（测试 pass/fail、缺陷） | `progress`、`eval_score`（可选写入 observation 扩展字段） |

### 5.2 Director directive → 现有 AgentLoop 落点

| directive | AgentLoop 执行方式 | 复用现有机制 |
| --- | --- | --- |
| `compress_context` | 先 `bb.snapshot()`；把旧观察/对话摘要成一条 `context_summary` 写黑板；只保留 pinned keys 与最近 k 条观察；重算 `context_tokens` | 黑板快照/恢复 |
| `degrade_resources` | 设置 `resource_policy`（`model_tier`、`disabled_tools`、`max_tokens_per_tick`）；Planner 的 LLM 调用与工具注册表在调用前读取该策略；在结果里披露"曾降级" | Planner 接口、工具注册表 |
| `restore_resources` | 清除 `resource_policy` 覆盖，恢复默认 | 同上 |
| `reflect` | 用最近失败事件（签名/次数/节点）做一次有上限的反思（LLM 或规则），结果写 `bb["reflection"]`；不得改树 | 黑板 + Planner 可选调用 |
| `switch_strategy` | 构造 `pending_replan = {"reason": "director:repeat_failure", "avoid_signature": sig, "require": ...}`，走现有 `AgentLoop._apply_pending_replan` → `planner.plan(goal, state, reason)` → `compile_tree` 校验 → `runtime.hot_swap`；编译失败保留旧树并记 `replan_rejected` | **现有 `pending_replan` → `hot_swap` 热替换链路** |
| `pause_escalate` | 跳出 `run()` 循环；`RunReport.status = "ESCALATED"`；黑板快照落盘（`bb-snap-<tick>`）；把 `escalation` packet 作为向用户的结构化提问；保留 `lines`/部分产物 | `RunReport`、黑板快照 |
| `abort` | 同上但不提问，状态 `ABORTED` | 同上 |

### 5.3 适配器草图（不修改现有 `bt_agent/` 即可挂载）

```python
director = Director(run_id) if config.director_enabled else None
status = Status.RUNNING
while runtime.tick_count < max_ticks:
    res = runtime.tick()
    if director is not None:
        obs = build_observation(res, runtime, bb, usage_meter, context_probe)
        for d in director.on_tick(obs):           # 每 tick 至多 1 条
            effect = apply_directive(d, agent_loop, runtime, bb)   # 见 5.2 表
            director.ack(d, current_tick, "agent-loop", effect)
            if d["action"] in ("pause_escalate", "abort"):
                return RunReport(status="ESCALATED", ..., escalation=d.get("escalation"))
    if res.pending_replan:
        agent_loop._apply_pending_replan(res.pending_replan, res.tick)
        continue
    if bb.get("finished"):
        break
if director is not None:
    director.finalize(runtime.tick_count, "DONE" if bb.get("finished") else "MAX_TICKS")
```

接口契约：

1. **采样时机**：每个 tick 结束（拿到 `TickResult` 之后）调用一次 `on_tick`；阶段边界可额外调用 `on_phase_end`（等价于补一次 observation）。
2. **应用时机**：directive 在**下一 tick 之前**应用，尽量在当前循环迭代内完成（`compress/degrade/reflect/pause` 立即生效；`switch_strategy` 作为 `pending_replan` 在下一步 replan 生效）。
3. **顺序保证**：先 observation → 再 directive → 再 applied；`director.ack` 后才会在后续 tick 产出 outcome。
4. **故障隔离**：`on_tick` 任何异常都被捕获并降级为"pass-through + 记一条 `director_error` 事件"，不阻断主循环；Director 无网络、无 LLM 调用，时延上界为一次内存规则匹配。
5. **不变量**：Director 不修改验收标准、不调用工具、不写 `bb` 业务键；所有副作用经由 Executor 执行并留 `applied` 回执。
6. **兼容**：`director_enabled=False` 时现有 32 项 demo 断言路径完全不变。

---

## 6. 失败模式与反模式

| # | 失败模式 / 反模式 | 症状 | 根因 | 防护 |
| --- | --- | --- | --- | --- |
| 1 | Director 每 tick 调 LLM | 延迟与成本失控、不可复现 | 把元控制当决策器 | Director 纯确定性规则；LLM 只由 `reflect`/`switch_strategy` 触发且限量 |
| 2 | 越权写树/直接改工具参数 | 行为不可预测、难定位 | 分层边界模糊 | directive 仅允许 7 个动作；Executor 独占树与工具 |
| 3 | 无滞回/无防抖 | 压缩-增长-压缩、降级-恢复-降级抖动 | 单阈值 + 单次采样 | 双阈值、N-of-M、EWMA、dwell、冷却、每 tick 1 动作 |
| 4 | 多动作同 tick 同时触发 | 效果无法归因 | 规则独立触发 | 优先级选 1 条 + `held_rules` 记录被挡下的规则 |
| 5 | Goodhart：为"通过"而降低验收 | 分数变好、质量变差 | Director 能影响 Evaluator | 验收标准不可变；Evaluator 独立；降级必须披露 |
| 6 | 静默降级 | 用户事后才发现模型/工具被换 | 只写内部日志 | `applied` 与 `result` 披露降级/恢复；最终报告列出 `directive_counts` |
| 7 | 上下文压缩丢关键约束 | 压缩后反复问同样问题、验收遗漏 | 摘要无保留键 | `preserve_pinned_keys` + 先快照再压；压缩后 outcome 校验 |
| 8 | 升级信息贫乏 | 用户只看到"卡住了" | packet 缺结构化字段 | packet 强制含 blocker / spent / tried / options / preserve |
| 9 | 换策略后无限重试 | 成本烧到上限才发现无效 | 无签名上限 | 每签名 ≤1 次换策略；换后同签名再失败 ≥2 直接升级 |
| 10 | 把瞬态网络错误当逻辑失败升级 | 过早打扰用户 | 未区分错误签名/失败温度 | 签名归一 + 温度阈值 + 2 连击防抖；先降级/重试再升级 |
| 11 | 只看已消耗不看预测 | 降级太晚，已越预算 | 指标只有 used/limit | `forecast_pressure` 早触发；used/limit 只做硬上限 |
| 12 | 审计流塞进 LLM 上下文 | 上下文更膨胀、成本上升 | 把日志当记忆 | 审计流独立落盘；上下文只放摘要/结论 |
| 13 | 回放漂移 | 同日志重放结果不同 | 阈值硬编码在代码里、含时钟/随机 | 阈值随 `policy` 事件落盘；`policy_version` 升版；确定性校验 |
| 14 | 过度搬运 L4D | 隐藏难度、制造峰谷、每帧计算 | 忽略场景差异 | 只搬"观测→调节→可解释"骨架；显式审计；事件+节流采样 |
| 15 | 简单任务强上 Director | 增加延迟和复杂度、无收益 | 不满足选型条件 | 仅长时程、多阶段、成本/体验敏感任务启用；默认关闭（呼应 [[conclusion/selective-transfer-not-wholesale]]） |
| 16 | Director 自身成本过大 | 每 tick 做全量统计/搜索 | 复杂度失控 | O(1) 更新 + 固定窗口（8 tick）+ 固定规则表 |

---

## 7. 最小实现伪代码

```text
config = DirectorConfig()                      # 所有阈值集中只读，随 policy 事件落盘
state  = fresh_state()                         # EWMA, streaks, level, cooldowns, signatures

on_start():
    emit("policy", tick=0, {policy_version, thresholds: config})

on_tick(obs):                                  # 每 tick 结束调用一次；返回 0 或 1 条 directive
    m = update_metrics(state, obs)             # α=0.35/0.40 EWMA；burn->forecast；stagnation；签名回合
    update_latched_signals(state, m)           # budget/latency: 连续 2 次越线置位, ≤退出阈值清除
    update_level(state, m)                     # 每 tick 最多升 1 档；calm 驻留 2 次才降 1 档
    directive, held = select(state, m)         # 优先级 100/70/65/60/50/40，守卫通过才发
    emit("observation", m, state.level, state.signals, held)
    evaluate_due_outcomes(state, m)            # issued+delay 到期的指令 -> effective/ineffective
    if directive:
        state.cooldowns[directive.action] = tick
        emit("directive", directive)
    return [directive] if directive else []

select(state, m):
    if post_switch_failures(sig) >= 2:        return escalate("blocker_unresolved")
    if used_ratio >= 0.95 or tick >= max_ticks: return escalate("budget/step_cap")
    if m.context_fill >= 0.80 and cooldown_ok(compress):
        return compress(target=0.42, pinned=["goal","plan_version","acceptance"])
    if state.level >= 2 and consecutive >= 2:
        if not reflected_episode and cooldown_ok(reflect): return reflect()
        else: held += ["reflect:..."]
    if state.level >= 3 and episode_failures >= 3 and sig:
        if not reflected_episode: held += ["switch:requires_reflect"]
        elif switches[sig] >= 1:  held += ["switch:already_switched"]
        elif cooldown_ok(switch): return switch_strategy(avoid=sig)
    if budget_signal or latency_signal:
        if state.degraded: held += ["degrade:already_degraded"]
        elif cooldown_ok(degrade): return degrade(tier="economy", disable=["optional.web_search"])
    if state.degraded and restore_streak >= 3:
        return restore(tier="standard")
    return None, held

ack(directive, tick, applied_by, effect):      # Executor 应用后回执
    emit("applied", directive_id, effect)
    update_flags(directive.action, directive.params)   # reflected / degraded / switches[sig]
    schedule_outcome(directive, due=tick+delay(action))

on_end(status):
    emit("result", {status, ticks, tokens, directive_counts, level, metrics_final})
```

可运行实现见 `projects/agent-bt-loop-demo/director/director_demo.py`（846 行，仅标准库，含 12 项内建验收检查）。

---

## 8. 可运行演示与真实输出

### 8.1 脚本化长任务轨迹（确定性，无随机）

| tick | 阶段 | 注入的压力 | 预期 Director 行为（实际发生见 8.2） |
| --- | --- | --- | --- |
| 1–9 | normal | 上下文 +0.065/tick | tick 9 达 0.825 → `compress_context` |
| 10–16 | expensive_slow | 2600 token/tick、2600ms/tick | 预算预测越 1.0、延迟比越 1.5 → `degrade_resources`（economy、关慢工具、burn/延迟 ×0.5） |
| 17–21 | normal | — | 压力清除满 3 次检查 → `restore_resources` |
| 22–24 | flaky_source | 每 tick 2 失败，签名 `web_403:source_b` | 温度越 0.55 → `reflect`；连续 3 次 → `switch_strategy`（换源后恢复 progress） |
| 25–27 | normal_after_replan | — | 换策略 outcome=effective；温度衰减 |
| 28–32 | hard_blocker | 签名 `auth_required:api_x`，换策略后依旧失败 | `reflect` → `switch_strategy`（outcome=ineffective）→ 换后同签名失败 2 次 → `pause_escalate` |

### 8.2 运行命令与真实结果

```powershell
cd projects/agent-bt-loop-demo/director
$env:PYTHONUTF8 = 1
python director_demo.py --replay-out replay-sample.jsonl
```

环境：Python 3.13.12，零第三方依赖。结果：**exit code 0**，`checks: 12/12 PASS`，写出 `replay-sample.jsonl`（72 行）。

核心摘要（原样）：

- `status: ESCALATED at tick 32 (level 4 STOP)`
- `tokens: 32875 / 90000 (36.5%), final forecast_pressure=0.48`
- `level path: 0 -> 1 -> 2 -> 1 -> 2 -> 3 -> 4`
- `directives: {"compress_context": 4, "degrade_resources": 1, "pause_escalate": 1, "reflect": 2, "restore_resources": 1, "switch_strategy": 2}`
- `final metrics: context_fill=0.745, failure_temperature=0.907, retry_rate=0.769, consecutive_failures=5`

指令时间线（来自程序输出）：

| tick | 指令 | rule_id | 关键证据 | outcome |
| --- | --- | --- | --- | --- |
| 9 | d-001 `compress_context` | `context.high_fill` | `context_fill=0.825` → 0.42 | t11 effective |
| 12 | d-002 `degrade_resources` | `resource.latency_slo_breach` | `forecast=1.02`、`latency_ratio=1.81` | t16 effective |
| 15 | d-003 `compress_context` | `context.high_fill` | `context_fill=0.870` → 0.42 | t17 effective |
| 19 | d-004 `restore_resources` | `resource.pressure_cleared` | 连续 3 个检查低于退出阈值 | t21 effective |
| 21 | d-005 `compress_context` | `context.high_fill` | `context_fill=0.820` → 0.42 | t23 effective |
| 23 | d-006 `reflect` | `failure.reflect_before_switch` | `failure_temperature=0.577`、连续 2 次失败 | t25 effective |
| 24 | d-007 `switch_strategy` | `failure.switch_strategy` | 签名 `web_403:source_b`、回合失败 3 次 | t26 effective |
| 27 | d-008 `compress_context` | `context.high_fill` | `context_fill=0.810` → 0.42 | t29 effective |
| 29 | d-009 `reflect` | `failure.reflect_before_switch` | `failure_temperature=0.662`、连续 2 次失败 | t31 effective |
| 30 | d-010 `switch_strategy` | `failure.switch_strategy` | 签名 `auth_required:api_x`、回合失败 3 次 | t32 **ineffective** |
| 32 | d-011 `pause_escalate` | `blocker.unresolved_after_switch` | 换后同签名再失败 2 次；packet：options=3、tried=10 | 终态 |

内建验收检查输出（原样）：

```text
  [PASS] schema_and_seq: 72 events, seq 1..72
  [PASS] one_directive_per_tick: 11 directives on 11 distinct ticks
  [PASS] directives_explainable: 11 directives have rule_id/reason/evidence/params
  [PASS] compress_triggers_and_cooldown: ticks=[9, 15, 21, 27]
  [PASS] degrade_once_then_restore: degrade@12, restore@19
  [PASS] reflect_precedes_switch: reflect ticks=[23, 29], switch ticks=[24, 30]
  [PASS] no_repeat_switch_for_same_signature: signatures=['web_403:source_b', 'auth_required:api_x']
  [PASS] guards_hold_instead_of_thrashing: ticks with held rules and no directive=[13, 14, 16, 31]
  [PASS] escalation_packet_complete: tick=32, options=3, tried=10
  [PASS] outcome_verdicts_discriminate: effective=9, ineffective=1
  [PASS] replay_deterministic: 72 events identical across two runs
  [PASS] replay_jsonl_roundtrip: 72 lines stable under json.dumps/json.loads
checks: 12/12 PASS
replay: replay-sample.jsonl (72 lines JSONL)
exit 0
```

值得注意的两个真实细节：

- **防抖生效**：tick 11 延迟比首次越线（`latency_ratio=1.57`）时并未触发，tick 12 第二次越线（1.81）才置位延迟信号并降级；tick 12 虽 `forecast_pressure=1.02` 但只越线 1 次，预算信号仍为 false（cause 只记录 `latency_slo_breach`）。
- **守卫而非重试**：tick 31 没有发出任何指令，但 observation 记录了 `held_rules`（`reflect:already_reflected_episode`、`switch_strategy:signature_already_switched`），tick 32 随即升级——审计里能看到"为什么没动作"。

产物：

- `projects/agent-bt-loop-demo/director/director_demo.py`：Director 类、确定性长任务模拟器、12 项验收检查、摘要输出。
- `projects/agent-bt-loop-demo/director/replay-sample.jsonl`：本次运行生成的 72 行 JSONL 审计回放样本。

---

## 9. 验收测试清单

| # | 类别 | 测试 | 期望 | demo 覆盖 |
| --- | --- | --- | --- | --- |
| 1 | 契约 | 每条事件含 `schema/run_id/seq/tick/kind/data`，`seq` 从 1 连续 | 全量通过 | ✅ `schema_and_seq` |
| 2 | 反抖动 | 每 tick 至多 1 条 directive | 计数等于去重 tick 数 | ✅ `one_directive_per_tick` |
| 3 | 可解释 | 每条 directive 有 rule_id / reason / evidence / params 且动作在白名单 | 100% | ✅ `directives_explainable` |
| 4 | 上下文 | 压缩触发时 `context_fill ≥ 0.80`；两次压缩间隔 ≥ 冷却；压缩后保住 pinned keys | 满足 | ✅ `compress_triggers_and_cooldown` |
| 5 | 预算/延迟 | 预测越界或延迟越 SLO → 降级；压力清除满 3 次检查后恢复；只降 1 次 | 满足 | ✅ `degrade_once_then_restore` |
| 6 | 失败阶梯 | 反思先于换策略；换策略必须带 avoid_signature；同签名不重复换 | 满足 | ✅ `reflect_precedes_switch`、`no_repeat_switch_for_same_signature` |
| 7 | 守卫可见 | 被冷却/上限挡下时 `held_rules` 非空且不发指令 | 至少 1 个 tick | ✅ `guards_hold_instead_of_thrashing` |
| 8 | 升级包 | 终态为 `pause_escalate`；packet 含 blocker / spent / tried / options≥2 / preserve；status=ESCALATED；level=4 | 满足 | ✅ `escalation_packet_complete` |
| 9 | outcome | 同一运行同时出现 effective 与 ineffective；换策略失败那次判 ineffective | 满足 | ✅ `outcome_verdicts_discriminate` |
| 10 | 确定性 | 同输入两次运行事件逐字段一致 | 一致 | ✅ `replay_deterministic` |
| 11 | 回放格式 | 每行 JSON dumps/loads 往返稳定 | 72/72 | ✅ `replay_jsonl_roundtrip` |
| 12 | 滞回降档 | 平静驻留 2 次后等级下降 1 档；升档每次最多 1 档 | 满足 | ⚠️ 行为在 demo 中发生（t18 `2→1`），未单独断言 |
| 13 | 防抖反向 | 单 tick 尖峰（仅 1 次越线）不置位信号、不触发降级 | 满足 | ⚠️ demo tick 11–12 实际发生，未单独断言 |
| 14 | 硬上限 | `budget_used_ratio ≥ 0.95` 或 `tick ≥ max_ticks` 触发 `pause_escalate`（或无人值守 `abort`） | 满足 | ❌ 待补：demo 走的是 blocker 升级路径 |
| 15 | 集成回归 | Director 关闭时现有 `tests/test_demo.py` 32 项断言不变；打开时跑通 3 个现有场景 | PASS | ❌ 待补（需要 Lead 合并适配器） |
| 16 | 真实 LLM 对照 | 同任务：纯 ReAct loop vs BT+Director 的成功率、token、恢复时间、升级准确率 | 有统计结论 | ❌ 待做（HANDOFF 第 1 项） |
| 17 | 故障隔离 | Director 抛异常时主循环继续并记录 `director_error` | 不阻断 | ❌ 待补（适配器层） |
| 18 | 隐私 | 审计流不含完整 prompt/工具原始返回；签名已归一化 | 抽查通过 | ⚠️ 设计约定，demo 签名即归一化 |

---

## 10. 设计取舍：被否决的方案

| 被否决方案 | 否决原因 |
| --- | --- |
| 用 LLM 当 Director，每 tick 读全量状态决定调节 | 成本/延迟高、不可复现、与"LLM 只在 plan/replan 介入"的既定结论（[[conclusion/bt-skeleton-for-agents]]）冲突 |
| Director 直接改行为树节点或工具参数 | 越权、不可审计、出问题难定位；违反 §2 单向数据流 |
| 合成单一 "health score" 一个阈值触发 | 指标异质（上下文/预算/失败/延迟）无法归一，单分数不可诊断；本文用分维信号 + 等级状态机 |
| 只用 `used/limit ≥ 0.9` 硬上限，不做预测 | 太晚，降级时已经花爆；无法在早期用便宜档省下预算 |
| 照搬 L4D 的隐藏强度调节（不告诉玩家） | Agent 必须可解释、可回放、可向用户披露降级与试错 |
| 每次失败都反思/换策略 | 反思与 replan 都是 LLM 调用，成本爆炸且引入抖动；改为回合上限 + 签名上限 + 先反思后换 |
| 允许同签名无限换策略直到预算耗尽 | 浪费预算、延迟升级；硬规则"换后同签名再失败 ≥2 次即升级" |

---

## 11. 限制、证伪条件与下一步

**限制（必须如实标注）**

- demo 是**确定性模拟器**（脚本化阶段 + 模拟执行器回执），不是真实 LLM/BT 运行时；数字（tokens、latency、context_fill）是构造的压力轨迹，用来验证治理逻辑与审计格式，不代表真实任务分布。
- 阈值是**示例默认值**（`director-v1`），未在真实长任务上校准；不同任务家族的预算/延迟刻度不同，需要按任务契约配置。
- L4D AI Director / Drama Manager / Storylets 引用为检索摘要级（raw 文件 E1–E3、D1），未做原文逐页核验。
- 适配器对现有 `bt_agent/` 的接入（§5）已由 `director/agent_director_adapter.py` 落地并接入真实 `AgentLoop/Runtime`；集成回归 `tests/test_director_adapter.py` 20 checks PASS（见 §13）。
- outcome 判据（2 tick / 4 tick 窗口）是启发式的；例如延迟 EWMA 收敛较慢，降级 outcome 窗口设为 4 tick 才判 effective。真实系统应按动作类型定义可配置评估窗口。
- 错误签名归一化规则（`category:object`）尚未标准化，需要和工具层 schema 一起定义。

**证伪条件**

- 若在真实多工具长任务对照中，BT+Director 相比"BT+简单重试上限"在成功率/成本/恢复时间/升级准确性上无显著收益，或 Director 自身开销（规则计算 + 增加的 replan/反思调用）抵消了节省，则该设计在那些任务上应撤下（呼应 [[conclusion/selective-transfer-not-wholesale]] 的选型条件）。
- 若真实任务中误升级率（用户认为"不该问却问了"）> 可接受阈值，则需要提高升级门槛或引入用户偏好通道，而不是继续加规则。
- 若同一策略在真实数据上频繁出现"换策略后仍失败却不属于外部阻塞"（例如只是需要更多重试），说明"换后同签名 ≥2 次即升级"过于激进，需按错误类别区分。

**下一步**

1. 把 §5.3 适配器接入 `projects/agent-bt-loop-demo/bt_agent/`（Lead 合并共享文件时），加开关 `director_enabled`，跑通现有 3 场景并保持 32 项断言。
2. 在 HANDOFF 第 1 项受控 benchmark 中加入 Director 开关组（纯 ReAct / BT / BT+Director），输出成功率、token、延迟、升级精准率。
3. 用真实运行日志替换脚本化轨迹，重放校准阈值并冻结 `director-v1.1` 阈值表。
4. 补 §9 中 ❌/⚠️ 的断言（硬上限升级、滞回降档、单尖峰防抖、故障隔离）。

---

## 12. 集成落地（2026-12-20）

- 可用适配器：projects/agent-bt-loop-demo/director/agent_director_adapter.py，DirectedAgentLoop 组合真实 bt_agent.AgentLoop / Runtime：每 tick 从 runtime 结果构造 observation 交给 Director.on_tick，仅执行白名单指令（compress_context / reflect / switch_strategy -> pending_replan 热替换 / degrade_resources / restore_resources / pause_escalate / abort），并调用 director.ack 记录效果。
- 集成回归：tests/test_director_adapter.py -> 20 checks PASS。健康场景 0 指令完成；顽固阻塞场景触发 degrade_resources -> reflect -> switch_strategy（真实 replan 热替换，plan_version 递增）-> pause_escalate，final_level=4，escalation packet 存在，ticks<=max_ticks；两次运行 ticks/directives/event count 完全一致。
- 修复记录：初版适配器在 pending_replan 时提前 continue 导致 Director 未观测；改为先观测/执行指令再处理 replan。
- 局限：适配器 observation 中 latency_ms 目前为 0、context_fill 为黑板规模启发式估算；token 为启发式估算；尚未接入真实 LLM / 外部计量。

## 13. 关联

- 实体：[[entity/ai-director]]、[[entity/needs-and-schedules]]、[[entity/storylets]]、[[entity/perception-system]]、[[entity/blackboard-architecture]]、[[entity/behavior-tree]]
- 综合：[[synthesis/perception-blackboard-pacing]]、[[synthesis/traditional-game-ai-to-agent-hierarchy]]
- 结论：[[conclusion/bt-skeleton-for-agents]]、[[conclusion/selective-transfer-not-wholesale]]、[[conclusion/perception-blackboard-agent-state]]、[[conclusion/agent-believability-under-constraints]]
- 调研：[[reports/deep-research-game-ai-for-agents]]（§2.7、§7 开放问题 3）
- 代码与产物：`projects/agent-bt-loop-demo/director/director_demo.py`、`projects/agent-bt-loop-demo/director/replay-sample.jsonl`、`projects/agent-bt-loop-demo/bt_agent/agent.py`、`projects/agent-bt-loop-demo/bt_agent/bt_core.py`
- 原始来源：`raw/documents/2026-12-19-traditional-game-ai-sources.md`（E1–E3、D1、F1/F2）
