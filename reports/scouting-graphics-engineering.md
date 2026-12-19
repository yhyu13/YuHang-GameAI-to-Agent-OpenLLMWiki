# YuHang-OpenLLMWiki 落地探查报告（第二分册）：图形学、渲染、引擎与实验工程

> **执行探查角色**：Orca Worker explorer (`repo_scout_2`, id: `fjk04ig54yj3dwb577ad80dt`)  
> **审阅与整合**：Lead Agent  
> **探查日期**：2026-12-11  

---

## 一、 探查成果与关键项目拓扑

本次探查覆盖了本机 `C:/Git-repo-AI/` 下的 6 个关键图形、渲染、引擎与实验工程：
1. **DDGI-ReSTIR-Neural-Lesson**：现代实时全局光照与神经表征高密度教程（14 个核心教案，15万+字，60+ 道自测题）。
2. **5_RenderDoc**：硬件底层反编译、调试追踪与自动化 MCP 智能体套件（含 `analysis_out/` 真实帧快照、`RenderDocMCP` 六门禁自动化、`RenderDocSAM` 选区分割）。
3. **UE5_Training_MCP**：基于真实 Unreal MCP 提取开发上下文的垂直领域 Qwen3.5 (0.8B/2B/4B) LoRA 微调与基准评测流水线。
4. **TapNow**：生成式 AI 视频管线与黑客松分镜切片（赛前预生成 + 客户端状态机拼接架构）。
5. **self-driving-lab-for-phage-therapy**：自主生物实验室 DBTL（设计-构建-测试-学习）闭环工程，具备严格的实体生命周期与故障正交分类契约。
6. **8_Game**：
   - `DOOM3_AINative`：Win11 x64 现代化重构，Carmack's Reverse 模板阴影体与经典 HLSL 编译验证链；
   - `VibeGames`：WebGPU+TSL 驱动的 DDGI 探针、潜变量神经纹理 (SIGGRAPH 2026 前瞻) 与 ReSTIR 时空重采样；
   - `mini-browser-games` & `OpenGame`：50+ 单文件 WebGL 原型与 TypeScript 游戏引擎。

---

## 二、 现有工程资料到 OpenLLMWiki `raw/` 的映射矩阵

- **raw/documents/**：
  - `rendering/curriculum/`：`DDGI-ReSTIR-Neural-Lesson` 教程与数学推导；
  - `renderdoc/handbook.md`：`5_RenderDoc` 高级案例汇编与 API 机制；
  - `rendering/ddgi_debug_report.md`：VibeGames DDGI 探针实测与 Chrome 注入失败报告；
  - `rendering/neural_texture_siggraph.md`：从 PBR 贴图到潜变量神经纹理演进解析；
  - `systems/phage_lab_dbtl.md`：实验闭环协议与故障剥离标准。
- **raw/artifacts/**：
  - `renderdoc/snap730_dump/`：像素/顶点调试 JSON、Pass 列表、反编译 HLSL；
  - `renderdoc/mcp_suite/`：RenderDocMCP 自动化脚本与测试套件；
  - `shaders/doom3_classic/`：DOOM3 黄金着色器源码与 ABI 头文件；
  - `evaluations/ue5_lora_benchmark/`：0.8B/2B/4B Base vs FT 评测对比与失败用例。

---

## 三、 提炼的 10 大核心 Entity 概念

1. `entity/ddgi.md`：动态漫反射全局光照（八面体映射探针网格 + 切比雪夫可见度测试）。
2. `entity/restir.md`：储水池时空重要性重采样（1 spp 出近 1000 spp 效果的高频采样算法）。
3. `entity/neural-radiance-cache.md`：神经辐射缓存（小型神经网络拟合多跳间接光）。
4. `entity/neural-texture.md`：神经贴图与微表面材质（潜变量矩阵 + 小型 MLP 替代多张 4K/8K PBR 贴图）。
5. `entity/stencil-shadow-volumes.md`：模板阴影体（Carmack's Reverse 几何确定性硬阴影）。
6. `entity/renderdoc-pipeline-replay.md`：GPU 调试拦截重放机制（不可微硬件管线的终极测量器）。
7. `entity/cat-architecture.md`：Code-reuse / Adapter / Token-friendly 架构，确保 CPU/GPU 黄金单测字节级一致。
8. `entity/lora-domain-adaptation.md`：垂直领域低秩微调中的自评基准虚高与新鲜测试集衰减。
9. `entity/dbtl-closed-loop.md`：设计-构建-测试-学习闭环，物理批次与逻辑测试结果严格正交解耦。
10. `entity/spatial-temporal-hysteresis.md`：时空平滑滞后滤波（历史帧加权平抑噪声，代价为时间拖影）。

---

## 四、 提炼的 3 大系统张力 Synthesis 专题网络

### 1. `synthesis/realtime-gi-trilemma.md`
- **主题**：实时全局光照中“精度-算力-显存”的不可调和张力
- **关联实体**：ddgi, restir, neural-radiance-cache, spatial-temporal-hysteresis (4 实体)
- **核心张力**：DDGI 计算低廉但狭窄处产生背面漏光；ReSTIR 高频镜面极佳但多跳漫反射跨遮挡边界引发方差雪崩；NRC 泛化平滑但在线训练挤占帧预算；时空滤波平抑噪声却引入拖影。
- **衍生推论**：`conclusion/hybrid-gi-hierarchy.md`（工业引擎走向分层混合：DDGI 负责低频大尺度底色，ReSTIR 负责屏幕高频直接光，屏幕空间融合）。

### 2. `synthesis/geometry-vs-compute-paradigm.md`
- **主题**：经典几何流形光栅化与现代数据驱动计算管线的范式博弈
- **关联实体**：stencil-shadow-volumes, ddgi, cat-architecture, renderdoc-pipeline-replay (4 实体)
- **核心张力**：DOOM 3 阴影体数学精确但填充率过载击穿显存；现代 Compute-Driven 摆脱管线束缚但带来驱动级黑盒与沙箱调试断裂。

### 3. `synthesis/domain-small-model-eval-crisis.md`
- **主题**：领域专属小模型微调中的“自评泡沫与真值对齐危机”
- **关联实体**：lora-domain-adaptation, dbtl-closed-loop, cat-architecture (3 实体)
- **核心张力**：合成数据微调小模型在同源闭卷下自评虚高，面对新鲜引擎测试集发生泛化坍塌；必须将物理编译与真实抓帧作为第一判定准绳。

---

## 五、 时间序列前向回测 (Walk-Forward Backtesting) 验证点

- **2004 -> 2005 (阴影演进)**：回测证明模板阴影体因 Fillrate 爆炸与 Alpha 镂空不可解，被级联阴影图 (CSM) 迅速淘汰。
- **2018 -> 2019 (动态漫反射)**：回测精准命中 DDGI 探针技术的诞生与流行。
- **2019 -> 2020 (高频采样)**：回测精准命中 ReSTIR 时空储水池算法的横空出世。
- **2025 -> 2026 (实测偏差校准)**：
  - 实测验证 WebGPU 探针在背面几何因 Chebyshev 近似失效发生严重漏光；
  - 实测证实现代浏览器多进程沙箱导致 RenderDoc 进程注入失效，切断了 GPU 观测链路；
  - 实测证实 0.8B 小模型在真实引擎编译下语法错误率达 37.9%，确立垂直小模型容量瓶颈法则。

---

## 六、 2027 年前瞻工业落地方案推演

1. **工业引擎核心**: 硬件光追与神经辐射混合级联（Hybrid Nanite-ReSTIR-NRC，Nanite 承载几何，ReSTIR 负责直接光，NRC 补齐间接漫反射，NTC 替代 PBR 贴图）。
2. **跨平台与 Web**: C.A.T 分层规范下的 WebGPU 确定性探针管线（4-Kernel 纯计算着色器驱动 DDGI，搭配离线蒸馏轻量 MLP）。
3. **自愈开发基座**: MCP-Grounded 闭环自愈软件工厂（模型生成代码直通无头 RenderDoc/引擎沙箱编译运行，抓帧与测试日志驱动自修复）。
