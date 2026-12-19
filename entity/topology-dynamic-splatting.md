---
type: entity
category: concept
aliases:
  - 拓扑动态神经流体
  - MPM-GS
  - Topology-Dynamic Splatting
status: provisional
created: 2026-12-11
updated: 2026-12-11
---

# 拓扑动态神经流体 (Topology-Dynamic Neural Splatting)

### 定义 (Definition)
将连续介质力学（如物质点法 MPM / 光滑粒子流体 SPH）与神经高斯基元生命周期管理（裂变、湮灭、凝聚）深度耦合，用于实时表达流体飞溅、破坏断裂等非刚性拓扑突变物理过程的动态神经表征。

### 核心机制与特征 (Mechanisms & Properties)
- **动态生命周期控制**：在剧烈剪切应变下动态增删基元，防止拉伸失真与闪烁。
- **守恒律约束**：满足动量与质量连续性方程。

### 关联实体 (Related Entities)
- 基础表达: [[entity/3d-gaussian-splatting]]
