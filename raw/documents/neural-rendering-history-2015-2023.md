# 神经渲染历史演进档案 (2015–2023 Ground Truth)

本文档整理自图形学顶级会议（SIGGRAPH, CVPR, ICCV, ECCV）关于神经渲染的核心里程碑事实，作为前向滚动回测（Walk-Forward Backtesting）的不可变事实凭证。

---

## 阶段一：前 NeRF 时代 (2015–2019) —— 离散体素与显式几何的泥潭

- **2015–2017 (萌芽期)**：
  - 传统可微分渲染（Differentiable Rendering）主要尝试通过可微栅格化器（如 OpenDR, SoftRas）求导三维网格顶点。
  - 基于体素网格（Voxel Grid）的 3D 生成受限于 $O(N^3)$ 显存复杂度，空间分辨率被卡死在 $64^3$ 或 $128^3$。
- **2018–2019 (隐式曲面突破)**：
  - **DeepSDF & Occupancy Networks (2019)**：提出用坐标多层感知机（Coordinate-based MLP）将三维曲面表示为符号距离场（SDF）或占用场，打破了体素显存诅咒，实现了无限分辨率的连续几何表示。
  - **Scene Representation Networks (SRN, 2019)**：引入可微 Raymarching，但渲染仅能依靠步进算法逼近表面深度，面对透明度、烟雾或复杂毛发等半透明半漫反射介质彻底失效。

---

## 阶段二：连续隐式体积渲染统治期 (2020–2022) —— NeRF 爆发与速度救赎

- **2020 年里程碑：NeRF (Mildenhall et al., ECCV 2020)** [L30-L55]：
  - 核心突破：将古典光学体绘制（Volume Rendering）离散积分与坐标 MLP 结合，每个点输入 $(x,y,z,\theta,\phi)$，输出颜色与体密度 $(\mathbf{c}, \sigma)$。
  - 核心矛盾：极度耗时。每条光线需要采样 64~128 个点，单帧 1080P 渲染需要数千万次 MLP 前向计算，渲染一帧需要数秒至数十秒，无法实时交互。
- **2021–2022 年求速与多分辨率探索** [L60-L90]：
  - **PlenOctrees (2021) / TensoRF (2022)**：利用八叉树或张量矩阵分解（CP/VM 分解）换取推理速度，推向毫秒级渲染。
  - **Instant-NGP (Müller et al., SIGGRAPH 2022)**：提出多分辨率哈希网格编码（Multiresolution Hash Encoding），配合微型 MLP，将训练时间从数小时压缩至数秒，实时渲染达到 30–60 FPS。
  - **Mip-NeRF 360 (Barron et al., CVPR 2022)**：引入圆锥截台（Conical Frustum）积分投影，从数学上根治了 NeRF 的走样（Aliasing）问题。

---

## 阶段三：显式光栅化的暴力逆袭 (2023) —— 3DGS 横空出世

- **2023 年里程碑：3D Gaussian Splatting (Kerbl et al., SIGGRAPH 2023)** [L100-L135]：
  - 核心突破：彻底抛弃连续体渲染中沉重的 Raymarching 光线步进，重回显式渲染基元。使用各向异性三维高斯椭球（3D Gaussians）表示场景，通过高效的可微分视矢排序与瓦片式光栅化器（Tile-based Rasterizer），实现 1080P 下 100+ FPS 的实时渲染，且保留了与 NeRF 相当甚至更优的高频细节与视角依赖反射。
  - 留下的工程瓶颈：数百万个高斯基元带来巨大的存储与显存开销（数百 MB 到数 GB 场景文件）；缺乏多分辨率 LOD；几何结构松散导致非刚性形变极易破面撕裂。
