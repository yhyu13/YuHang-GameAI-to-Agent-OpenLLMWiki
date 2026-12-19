---
type: entity
category: pattern
aliases: [Smart Terrain, 智能地形, 智能区域, Annotated Environments]
status: provisional
created: 2026-12-19
updated: 2026-12-19
---

# Smart Terrain (智能地形)

### 定义
把 smart objects 的思想扩展到空间区域：场景中的区域/地块带有可用交互、资源、权限或情境信息（可坐、可躲、可生火、可触发事件），agent 通过查询/匹配找到合适地点并"占用"它执行行为。

### 核心机制与特征
- 区域标注（annotation）：位置/区域携带 affordance 标签、容量、前置条件与停留时长。
- 与 smart objects 同构：角色声明"我需要做什么 + 约束"，环境回答"去哪里做、是否空闲"。
- 游戏场景：模拟经营/潜行/开放世界 NPC 的作息与任务选址；对生产环境做语义标注（如 SEAL: Simple Entity Annotation Language）。
- 对 Agent 的映射：任务/协作的"环境槽位"——可用机器、可用目录、可调用的外部服务端点、可占用的文件锁/端口、可去的 mock/沙箱环境；agent 不是硬编码地点，而是查询环境注册表获得候选并占用（leasing/lock）。

### 边界与典型误区
- **概念边界模糊**：smart terrain 与 smart objects 常被混用；区别在于作用单元是"区域/位置"而非单个对象，且常带空间关系（可达性、占用）。
- **标注漂移**：环境动态变化后标注会过期；需要感知/刷新机制，而不是一次性静态配置。
- **不适用于**："去哪里"完全由任务决定且环境只有一个目标的情况——此时直接执行即可，做标注是过度设计。

### 关联实体 (Related Entities)
- 单对象版本: [[entity/smart-objects]]
- 概念基础: [[entity/affordance]]
- 环境查询: [[entity/environment-query-system]]
- 感知输入: [[entity/perception-system]]
