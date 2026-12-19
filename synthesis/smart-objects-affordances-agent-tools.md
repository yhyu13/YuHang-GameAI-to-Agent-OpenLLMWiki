---
type: synthesis
topic: "Smart Objects / Smart Terrain / Affordance 对 Agent 工具协议与环境的启示"
entities:
  - "[[entity/smart-objects]]"
  - "[[entity/smart-terrain]]"
  - "[[entity/affordance]]"
  - "[[entity/perception-system]]"
  - "[[entity/environment-query-system]]"
  - "[[entity/blackboard-architecture]]"
status: solid
updated: 2026-12-19
---

# Smart Objects / Smart Terrain / Affordance → Agent 工具协议

### 核心张力与权衡 (Core Tension & Trade-offs)
- 环境/工具的"自描述"程度 vs 声明与维护成本：smart object 把交互知识放到客体上，新增物件无需改角色逻辑；但每个对象都要写元数据，开放世界需自动标注。
- 静态工具目录 vs 动态可用性：affordance 是"对象 × 行动者状态"的关系，工具的可用性应随权限、占用、环境状态变化，而不是一份不变清单。

### 交互动力学分析 (Interaction Dynamics)
- 感知系统（如 UE AIPerception）把环境刺激归一化为黑板事实 → 行为树/规划器读黑板 → EQS/Utility 打分选择对象/位置 → 执行交互。
- The Sims 的 smart objects 让角色只需表达需求（饥饿/疲劳），物件声明"我能被怎么用"；映射到 Agent：工具目录（name/description/args schema/preconditions/effects）就是 smart objects 的 affordance 声明。
- Smart Terrain 进一步把"去哪里做"纳入环境（可用机器/目录/端点/锁），对应多 Agent 的环境槽位注册表与租约。
- Affordance 提醒：工具不仅要"存在"，还要被正确感知与描述（description、错误信息、accessibility tree），否则是假 affordance。

### 模式矩阵 / 方案对比 (Matrix & Comparative Analysis)
| 维度 | 传统 Smart Object | 现代 Agent 对应物 |
| --- | --- | --- |
| 交互声明 | 物件槽位/条件/效果 | Tool schema + preconditions + effects |
| 发现 | 感知 + 遍历附近物件 | 工具目录检索 + 环境状态查询 |
| 占用 | 物件容量/占用状态 | 锁 / 租约 / 并发配额 / 沙箱端口 |
| 选择 | 需求 + Utility 打分 | EQS/Utility 式评分器 / Jev Score |

### 衍生原子推论 (Derived Conclusions)
- [[conclusion/smart-objects-become-tool-protocol]]
- [[conclusion/perception-blackboard-agent-state]]
