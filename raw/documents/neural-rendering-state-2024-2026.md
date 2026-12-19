# 神经渲染技术现状与工业化矛盾档案 (2024–2026 Ground Truth)

本文档总结 2024 至 2026 年神经渲染在向工业引擎、硬件架构与影视游戏管线渗透过程中的核心技术实证与核心未决矛盾。

---

## 核心进展脉络 (2024–2026)

### 1. 基元表征与硬件交互演化 (Primitives & Memory Bandwidth) [L15-L45]
- **显存与存储压缩**：2024 年出现的 Scaffold-GS 与 Octree-GS，利用空间锚点与矢量量化（Vector Quantization），将千万级高斯压缩了 10~20 倍，使移动端加载大场景成为可能。
- **几何与反走样约束**：2DGS (2024) 引入二维扁平高斯圆盘，大幅优化了深度估计与法线重构质量；Mip-Splatting 引入抗走样高斯滤波，消除了快速缩放时的针状闪烁噪点。
- **GPU 硬件求交转向**：2025–2026 年，基于 GPU Compute Shader 的基数排序（Radix Sort）在大场景下遭遇显存带宽瓶颈（Memory Bandwidth Wall），硬件厂商与图形学界开始探索利用硬件光追核心（RT Core / DXR BVH）直接对高斯椭球做相交测试（Ray-Gaussian Intersection）。

### 2. 物理绑定与可微光照解耦 (Physics, Relighting & Dynamics) [L50-L85]
- **物理绑定仿真**：PhysGaussian (2024) 与 MPM-GS (2025) 将连续介质力学（物质点法 MPM）与高斯基元强绑定，赋予高斯弹性、塑性与沙土/流体动力学特性。但当拓扑发生剧烈破坏（如液体喷溅、破裂破碎）时，离散高斯的裂变与湮灭机制导致渲染严重闪烁。
- **PBR 材质逆分解 (Relightable 3DGS)**：2024–2026 年学界普遍尝试将球谐颜色（SH）解耦为法线、反照率（Albedo）、粗糙度（Roughness）和金属度。但在实时全局光照（Indirect Bounces）和次表面散射（SSS）计算中，由于无法低成本追踪高斯之间的漫反射反弹，重光照效果在动态光源下依然显得虚假塑料化。

### 3. 商业引擎深度集成现状 (Engine Integration in 2026) [L90-L130]
- **管线割裂痛点**：截止 2026 年底，Unreal Engine 5.6+ 与 Unity 虽然有了社区级或官方实验性的 3DGS 插件，但由于高斯渲染依赖半透明混合（Alpha Blending）从后向前排序，与虚幻引擎的主力几何管线 Nanite（依赖深度写入 Early-Z 剔除）产生根本性管线冲突。
- **遮挡剔除与阴影缺失**：高斯物体无法原生投射硬阴影（Shadow Map），也无法完美写入 G-Buffer，难以直接享受引擎自带的 Lumen 全局光照与虚幻后处理抗锯齿（TSR）。
