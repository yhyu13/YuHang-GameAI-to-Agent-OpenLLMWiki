---
type: entity
category: architecture
aliases:
  - NeRF
  - 隐式神经辐射场
  - 神经辐射场
status: solid
created: 2026-12-11
updated: 2026-12-11
---

# 隐式神经辐射场 (Implicit Neural Field)

### 定义 (Definition)
一种使用连续坐标多层感知机（Coordinate-based MLP）将连续三维空间的辐射度（Radiance）与体密度（Volume Density）参数化表达，并借助古典体积积分实现视点合成的可微分场景表征。

### 核心机制与特征 (Mechanisms & Properties)
- **连续性表达**：突破离散体素网格的显存分辨率上限，具备无限空间连续性。
- **Raymarching 体绘制开销**：沿每条视线采样数十至上百点做前向积分，计算量随像素分辨率线性爆发。

### 边界与典型误区 (Boundaries & Common Fallacies)
- **典型混淆**：不要与显式几何点云混淆；NeRF 本身不包含任何显式三角面或多边形边界，其几何信息隐式编码于密度场的零等值面。

### 关联实体 (Related Entities)
- 进化替代: [[entity/3d-gaussian-splatting]]
- 结合延伸: [[entity/neural-radiance-caching]]
