# YuHang-OpenLLMWiki: 具备时间序列前向回测与反脆弱预测能力的 Obsidian 知识库模板

**YuHang-OpenLLMWiki** 是由 Yu Hang 主导、基于 Obsidian 构建并专为与 AI Agent 深度协作设计的领域知识库生产级模板。
它将 Karpathy 的“LLM Wiki 编译”理念工程化，并通过**严格前向滚动回测（Walk-Forward Backtesting）**与**波普尔反事实证伪协议**，使知识库具备从历史技术偏差中自我纠错迭代、并高置信度预测未来工业落地方案的能力。

---

## 🌟 核心突破与特色功能

1. **零未来窥探的时间序列滚动回测 (Walk-Forward Backtesting)**：
   - 彻底告别凭空脑洞与谄媚迎合。推演 $T+1$ 年时严格阻断 $\ge T+1$ 年事实，经受历史真值（Ground Truth）对抗检验。
   - 历史回测偏差强制写回知识库实体与规则层，实现“错误反哺系统”的反脆弱闭环。
2. **可视化审计大屏 (`reports/visual-report.html`)**：
   - 仓库内附带自包含、支持离线交互的现代可视化报告，涵盖 2015–2026 全量回测准确率走势图、9 轮判定卡片矩阵与 2027 四大预测方案。
3. **固化预测通用技能 (`skills/walk-forward-predict/SKILL.md`)**：
   - 将“事实切片 $\to$ 样本外盲测 $\to$ 真值审计计分 $\to$ 偏差写回失效级联”的方法论固化为通用 Agent Skill，可直接复用于其他技术与行业知识库。
4. **可选派生视图外挂 (`skills/wiki-visualize/`)**：
   - 只读读取 canonical 卡片，生成自包含架构派生视图与 manifest（`reports/derived/architecture/`）；Graphify 适配器目前为 placeholder。
5. **刚性 CLI 约束 (`bin/wiki-lint.mjs`)**：
   - 基于 AST 静态分析，强制检验 Frontmatter、拓扑度限制（Miller's Law 3~7 实体）、证据行号物理反链、失效证伪条件与反方铁人辩护。

---

## 📁 核心目录结构

```
YuHang-OpenLLMWiki/
├── .obsidian/               # Obsidian 图谱着色、Dataview 及核心工作区配置
├── .wikiignore              # 敏感信息过滤与安全忽略名单
├── AGENTS.md (agent.md)     # Agent 核心宪法：零谄媚、铁人辩护、回测写回闭环、可选外挂边界
├── schema.md                # Markdown Frontmatter 结构与正文规范
├── schema.json              # 供 CLI 机械校验的 JSON Schema
├── design.md                # 认识论哲学、知识编译 DAG 与前向回测认识论
├── canonical-terms.json     # 规范名词词库（同义词对齐与消歧）
├── reports/                 # 【可视化大屏、审计报告与只读派生视图】
│   ├── visual-report.html   # 自包含交互式大屏 (含回测准确率走势与 2027 预测)
│   ├── derived/architecture/# wiki-visualize 生成的架构派生视图与 manifest
│   └── README.md            # 报告说明与使用指引
├── skills/                  # 【固化的 Agent 技能与可选外挂】
│   ├── walk-forward-predict/# 通用前向滚动回测与预测技能
│   └── wiki-visualize/      # 可选派生视图外挂（架构图；Graphify 占位）
├── raw/                     # 【只读·人类领地】原始凭证、历史档案与对话 dump
│   ├── documents/           # 2015-2026 神经渲染历史真值与回测全量报告
│   └── sessions/            # 完整 AI 会话记录 (YYYY-MM-DD-slug.md)
├── entity/                  # 【原子概念】高浓度概念卡 (含历史误区与失效案例写回)
├── synthesis/               # 【论题中枢 (MOC)】限制 3~7 个实体的系统张力分析
├── conclusion/              # 【原子推论·抗脆弱认知】一文一主张，带铁人反辩与证伪条件
└── bin/
    ├── wiki-lint.mjs        # 基于 AST 与契约的刚性检查 CLI
    └── wiki-lint.ps1        # Windows 一键执行封装脚本
```

---

## 📊 2015–2026 神经渲染全量回测成绩单

| 回测窗口 | 输入截止年 | 盲测目标年 | 核心命中技术路径 (Hits) | 准确率评分 |
|---|:---:|:---:|---|:---:|
| **Window 1** | 2017 | **2018** | 预测体素网格必被抛弃，点云与连续隐式几何萌芽 | **75%** |
| **Window 2** | 2018 | **2019** | 命中坐标 MLP 连续距离场突破 (DeepSDF/OccNet) | **85%** |
| **Window 3** | 2019 | **2020** | 命中光学体绘制与坐标场结合 (**NeRF 诞生**) | **90%** |
| **Window 4** | 2020 | **2021** | 命中空间八叉树与张量分解加速 (PlenOctrees) | **85%** |
| **Window 5** | 2021 | **2022** | 命中多分辨率哈希网格 (**Instant-NGP**) 与圆锥反走样 | **92%** |
| **Window 6** | 2022 | **2023** | 精准命中可微瓦片光栅化显式基元 (**3DGS 诞生**) | **95%** |
| **Window 7** | 2023 | **2024** | 命中锚点压缩 (Scaffold-GS)、2DGS 法线重构与抗走样 | **90%** |
| **Window 8** | 2024 | **2025** | 命中连续介质力学绑定 (MPM-GS) 与神经漫反射解耦 | **88%** |
| **Window 9** | 2025 | **2026** | 命中硬件光追原生求交试验与虚幻引擎 Nanite 合流 | **86%** |

* **全周期综合加权平均准确率：87.3%**

---

## 🚀 快速上手与检验

```bash
# 运行刚性规范与反链自动化校验
npm run lint

# 生成架构派生视图（只读派生自 canonical 卡片）
npm run visualize:architecture

# 校验派生视图是否过期
npm run visualize:architecture:check
```

---

## 许可证
MIT License.
