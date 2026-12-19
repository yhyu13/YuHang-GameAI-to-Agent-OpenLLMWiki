---
type: entity
category: architecture
aliases:
  - RT-GS
  - 硬件光追原生神经基元
  - Hardware-RT Native Primitive
status: provisional
created: 2026-12-11
updated: 2026-12-11
---

# 硬件光追原生神经基元 (Hardware-RT Native Primitive)

### 定义 (Definition)
指经过紧凑量化与微网格（Micro-Mesh）化重构，能够直接被 GPU 硬件光追单元（RT Core / DXR BVH Traverser）执行硬件级光线求交与包围盒遍历，从而融入商业引擎硬件光追管线的新一代神经渲染几何图元。

### 核心机制与特征 (Mechanisms & Properties)
- **告别纯软件基数排序**：用硬件光线求交测试取代显存吞吐瓶颈显著的软件 Radix Sort。
- **原生多分辨率与 Early-Z 剔除**：直接利用 BVH 树层次实现视锥剔除与遮挡计算。

### 边界与典型误区 (Boundaries & Common Fallacies)
- **典型混淆**：不要与简单的粗糙三角化点云混淆；该基元依然保留了亚像素级神经高斯辐射度的连续过渡特性。

### 关联实体 (Related Entities)
- 前置演进: [[entity/3d-gaussian-splatting]]
- 光照互补: [[entity/neural-radiance-caching]]
