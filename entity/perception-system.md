---
type: entity
category: architecture
aliases: [Perception System, AI Perception, 感知系统, Senses]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Perception System (游戏 AI 感知系统)

### 定义
把游戏世界中的刺激（视觉、听觉、触觉、伤害等）转换为 AI 可查询的事实/刺激记录（谁在哪、发生了什么、是否仍可见）的子系统；典型实现如 Unreal AIPerception Component + Sight/Hearing 配置。

### 核心机制与特征
- 刺激（stimulus）→ 感知通道（sight/hearing/damage）→ 写入黑板/记忆；带感知范围、视锥、遮挡、遗忘/衰减。
- 与决策解耦：行为树只读黑板中的感知事实（如 TargetActor、LastKnownLocation），不直接扫描世界。
- 事件驱动 + 轮询结合：感知更新触发 Observer Aborts 重评估行为树。
- 对 Agent 的映射：工具输出/环境观察/用户消息都需要"感知归一化"成黑板结构；感知要有来源、时间戳、置信度与过期（agent 的 context 里不能把旧 observation 当现况）；"注意到环境变化"→ 触发重规划/抢占（如测试失败、文件变动、用户中断）。

### 边界与典型误区
- **感知 ≠ 事实**：游戏感知会有误听误视与记忆延迟；agent 的工具返回也可能过期/被截断，必须标记来源与时效。
- **典型混淆**：不是 [[entity/blackboard-architecture]] 的同义词——感知负责"采集并更新"，黑板负责"存储与共享"。
- **避免每 tick 全量扫描**：成本高；用事件/订阅/按需查询。

### 关联实体 (Related Entities)
- 存储: [[entity/blackboard-architecture]]
- 交互对象: [[entity/smart-objects]]
- 环境评分: [[entity/environment-query-system]]
- 触发重评估: [[entity/behavior-tree]]
