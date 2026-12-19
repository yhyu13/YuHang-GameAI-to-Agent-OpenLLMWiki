---
type: entity
category: pattern
aliases: [Smart Objects, 智能物件, 智能对象]
status: solid
created: 2026-12-19
updated: 2026-12-19
---

# Smart Objects (智能物件)

### 定义
把可交互对象（家具、道具、设施）本身建模为携带状态、可用交互/槽位与前置条件的"智能"实体；NPC 依据自身需求与物件提供的 affordance 发起交互，而不是把所有交互步骤写死在角色代码里。经典实践为 The Sims 系列。

### 核心机制与特征
- 物件声明：可执行什么交互、需要什么条件、产生什么效果（如椅子提供"坐下"、冰箱提供"拿食物"）、当前占用/状态。
- 角色侧只需知道"我的需求/目标"，环境侧提供"可用的互动选项"；新增物件不需改角色逻辑（数据驱动）。
- 与 Blackboard/Perception 配合：感知层发现附近 smart objects，行为层按需求与打分选择。
- 对 Agent 的映射：工具注册表（tool catalog）就是"agent 的 smart objects"——每个工具有 description、参数 schema、前置条件、效果、占用/并发锁；进一步：环境协议（files/API/UI 元素）自带 affordance 描述与状态，agent 动态发现可用操作集合。MCP 工具描述、A2A/Agent 协议、Computer Use 的 accessibility tree 都是方向。

### 边界与典型误区
- **典型混淆**：与 [[entity/affordance]] 区分——affordance 是"行动可能性"的认知概念，smart object 是工程上把该可能性封装进对象/数据的实现。
- **成本**：所有对象都要声明元数据；开放世界内容量大时需自动生成/标注（如 SEAL 标注语言），否则退化为手工穷举。
- **不要把所有逻辑塞进对象**：物件只应声明可交互性与效果，全局规划/策略仍由角色/规划器/Agent 承担。

### 关联实体 (Related Entities)
- 概念来源: [[entity/affordance]]
- 区域级扩展: [[entity/smart-terrain]]
- 共享状态: [[entity/blackboard-architecture]]
- 查询评分: [[entity/environment-query-system]]
