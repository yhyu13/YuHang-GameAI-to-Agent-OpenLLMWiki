---
type: entity
category: pattern
aliases: [Needs System, Schedules, 需求驱动 AI, 作息系统]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Needs & Schedules (需求与作息驱动)

### 定义
用内部需求/动机（饥饿、疲劳、社交、娱乐等）与日程/时间表驱动角色选择活动的系统；代表为 The Sims 的需求条 + smart objects 交互，以及模拟经营/开放世界中 NPC 的作息与任务表。

### 核心机制与特征
- 需求随时间衰减/上升；角色按当前最紧迫需求 + 环境可用 smart object 打分选择行为；满足后需求回落。
- 作息/日程给一天注入节奏：几点开店、几点巡逻、几点休息；与 Utility/Selector 配合生成"生动"日常。
- 紧急事件（火灾/战斗/玩家交互）通过优先级抢占打断日常。
- 对 Agent 的映射：agent 的"驱动力/守护任务"（安全审查、预算配额、上下文压缩、健康检查、定时学习/反思）+ 循环调度（heartbeat）；长任务 agent 需要类似"需求"的自检（成本超限→压缩/降级；置信度低→求助）。

### 边界与典型误区
- **纯需求系统缺少长程目标**：只靠打分容易短视；需与目标/规划器（[[entity/goal-oriented-action-planning]]）结合。
- **调度过密**：定时扫全部状态成本高；用事件+节流。
- **和 cron 定时任务区别**：schedules 是状态驱动的活动选择，不只是固定时间触发。

### 关联实体 (Related Entities)
- 交互对象: [[entity/smart-objects]]
- 选择架构: [[entity/utility-ai]]
- 全局节奏: [[entity/ai-director]]
