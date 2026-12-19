---
type: entity
category: concept
aliases: [Affordance, 可供性, 示能]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Affordance (可供性 / 示能)

### 定义
J.J. Gibson 生态心理学概念：环境中的对象/结构相对于行动者所"提供"的行动可能性（如椅子可供坐、门把手可供拉）；在游戏 AI 与 HCI 中工程化为对象/环境向 agent 暴露的可用交互与条件。

### 核心机制与特征
- 关系性：affordance 不是对象固有属性，而是"对象 × 行动者能力"的关系（小孩不能越过的高墙对成年人是可翻越的）。
- 可感知性：生态心理学强调行动者通过感知直接发现 affordance；工程上对应 perception + 交互提示（outline/prompt/accessibility tree）。
- 工程实现：smart objects 的交互槽位、游戏里的可用动词菜单、LLM 工具的 description + JSON schema、浏览器可访问性树的按钮 role。
- 对 Agent 的映射：给 agent 的工具说明不是"参数文档"而已，而是"什么状态/什么条件下可用、调用后世界会怎样变化"的 affordance 声明；环境状态变化应动态更新可用工具集合（被禁用/忙/权限不足）。

### 边界与典型误区
- **不区分 affordance 与 signifier**：可用性存在但未被 agent 感知等于不可用；工具文档/提示必须与真实能力一致，否则形成"假 affordance"。
- **与 smart objects 混淆**：见 [[entity/smart-objects]] 卡片边界说明。
- **别把 affordance 当作万能解释**：复杂任务仍需规划器组合多个 affordance（见 [[entity/goal-oriented-action-planning]]）。

### 关联实体 (Related Entities)
- 工程封装: [[entity/smart-objects]]
- 感知实现: [[entity/perception-system]]
- 工具/环境协议: [[entity/smart-terrain]]
