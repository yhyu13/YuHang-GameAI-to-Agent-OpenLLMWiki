# Schema Contract · 卡片元数据与正文规范

本库沿用 YuHang-OpenLLMWiki 的 raw → entity → synthesis → conclusion 知识编译结构。`npm run lint` 机械校验下列约束。

## 1. entity/*.md

```yaml
---
type: entity
category: concept        # concept | architecture | pattern | tool | problem
aliases: [别名1, 别名2]
status: solid            # provisional | solid | contested | archived
created: 2026-12-19
updated: 2026-12-19
---
```

正文必须包含：`### 定义`、`### 核心机制与特征`、`### 边界与典型误区`、`### 关联实体`。

## 2. synthesis/*.md

```yaml
---
type: synthesis
topic: "论题主题"
entities:                # 3 ~ 7 个 [[entity/xxx]] 链接
  - "[[entity/behavior-tree]]"
  - "[[entity/goal-oriented-action-planning]]"
  - "[[entity/utility-ai]]"
status: solid
updated: 2026-12-19
---
```

正文包含：核心张力与权衡、交互动力学分析、模式矩阵/方案对比、衍生原子推论。

## 3. conclusion/*.md

```yaml
---
type: conclusion
claim: "单一原子主张（≤60 字符）"
status: solid
confidence: high-inference   # fact | high-inference | hypothesis
evidence_sources:            # 必须指向已存在的 raw/ 文件（带行号）
  - "[[raw/documents/2026-12-19-traditional-game-ai-sources.md#L34-L38]]"
related_entities:
  - "[[entity/smart-objects]]"
falsification_condition: "在什么条件下该结论失效（≥10 字符）"
strongest_dissent: "反方最强论据 / Steel-man（≥10 字符）"
updated: 2026-12-19
---
```

正文包含：核心主张声明、论证链条（观察→演绎→排除备选解释）、证伪条件与失效边界、铁人反方论据、采纳代价与代偿。

## 4. raw/*.md（只读）

原始证据：视频逐字稿笔记、检索来源清单、会话证据、实验输出。引用格式 `[[raw/...#Lx-Ly]]`。除人类显式授权（`ALLOW_RAW_REORGANIZE=1`）外，不得修改已提交的 raw 文件。
