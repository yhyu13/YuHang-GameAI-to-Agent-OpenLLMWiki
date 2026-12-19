---
type: entity
category: architecture
aliases:
  - 3DGS
  - 3D 高斯泼溅
  - Gaussian Splatting
status: solid
created: 2026-12-11
updated: 2026-12-11
---

# 3D 高斯泼溅 (3D Gaussian Splatting)

### 定义 (Definition)
一种由空间中心位置、各向异性三维协方差矩阵、不透明度及球谐函数系数共同定义的显式可微分基元集合，通过 GPU 瓦片排序与光栅化（Tile-based Rasterization）实现实时高质量新视角合成。

### 核心机制与特征 (Mechanisms & Properties)
- **瓦片级极速光栅化**：将传统 NeRF 的重算开销转化为 GPU 高并行度的几何投射与深度排序。
- **显存带宽吞吐敏感**：数百万无序高斯图元导致严重的显存带宽开销与过绘制（Overdraw）。

### 历史误区与失效案例 (回测反馈写回)
- **误区 1 (Window 6 回测反馈)**：曾假设显式高斯能零成本取代传统点云，实际回测发现离散高斯在大视角倾斜移动时存在不可避免的膨胀变形（Dilation Artifacts）。
- **误区 2 (Window 7 回测反馈)**：曾假设静态高斯可直接应用于流体仿真，实际回测证实剪切形变下拉伸的高斯会导致严重视差穿帮，必须引入动态分裂与湮灭机制。
- **误区 3 (Window 9 回测反馈)**：纯软件 Compute Shader 基数排序在大场景（>1000万高斯）下遭遇显存带宽墙，无法无限横向扩展，必须走向硬件 BVH 光追原生求交。

### 关联实体 (Related Entities)
- 前置起源: [[entity/implicit-neural-field]]
- 硬件合流: [[entity/hardware-rt-native-primitive]]
- 物理结合: [[entity/topology-dynamic-splatting]]
