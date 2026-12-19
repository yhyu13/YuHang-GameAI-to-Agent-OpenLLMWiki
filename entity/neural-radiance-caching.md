---
type: entity
category: architecture
aliases:
  - 神经辐射缓存
  - NRC
  - Neural Radiance Caching
status: solid
created: 2026-12-11
updated: 2026-12-11
---

# 神经辐射缓存 (Neural Radiance Caching)

### 定义 (Definition)
在实时路径追踪管线中，使用紧凑在线训练的小型神经网络在低延迟下拟合多次间接漫反射与环境光弹射（Indirect Lighting Bounces），以极低硬件代价实现全动态无噪波全局光照的混合架构。

### 核心机制与特征 (Mechanisms & Properties)
- **动态间接光补齐**：消除传统离线烘焙光照贴图的死板限制。
- **极小参数量与推理预算**：单次推理控制在微秒级，完美匹配游戏 60+ FPS 预算。

### 关联实体 (Related Entities)
- 结合图元: [[entity/hardware-rt-native-primitive]]
- 互补架构: [[entity/implicit-neural-field]]
