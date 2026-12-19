---
type: entity
category: pattern
aliases:
  - 世界模型神经超视距LOD
  - World Model Neural LOD
  - 神经远景生成
status: provisional
created: 2026-12-11
updated: 2026-12-11
---

# 世界模型神经动态 LOD (World Model Neural LOD)

### 定义 (Definition)
在开放世界大场景渲染中，对视距 1000 米以上的超远景放弃传统几何网格与高斯加载，改由轻量级端侧生成式视频世界模型以极低显存流式投射自洽多视角全景帧的分层渲染范式。

### 核心机制与特征 (Mechanisms & Properties)
- **空间复杂度与视距解耦**：不论世界多大，远景数据吞吐量恒定为固定码率流。
- **多视角视差一致性**：由几何粗模提供深度先验，世界模型负责填补大气、云雾与微观细节。

### 关联实体 (Related Entities)
- 硬件配合: [[entity/hardware-rt-native-primitive]]
