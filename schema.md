# OpenLLM-Wiki 元数据与内容规范 (Schema Contract)

本文档定义了 OpenLLM-Wiki 中各级知识卡片的元数据格式（YAML Frontmatter）、内容结构及校验刚性约束。所有在此库中操作的 AI Agent 与人类协作者均必须遵循本规范。

---

## 1. 概念实体 (entity/*.md)

实体卡是知识库中的原子概念定义。一个实体代表一个独立、具备本体论意义的专有名词或领域概念。

### Frontmatter 约束
```yaml
---
type: entity
category: concept        # 枚举: concept | architecture | pattern | tool | problem
aliases:                 # 别名列表，供 Obsidian 双链消歧
  - 上下文腐烂
  - Context Degradation
status: solid            # 枚举: provisional (待验) | solid (稳固) | contested (有争议) | archived (归档)
created: 2026-12-11
updated: 2026-12-11
---
```

### 必须包含的正文结构
```markdown
# 实体名称

### 定义 (Definition)
一到两句话直述其本质属性（属 + 种差），杜绝模糊修辞与溢美之词。

### 核心机制与特征 (Mechanisms & Properties)
- 特征 1：...
- 特征 2：...

### 边界与典型误区 (Boundaries & Common Fallacies)
- **典型混淆**：不要与 [[entity/xxx]] 混为一谈，其根本区别在于...
- **适用边界**：仅在...条件下成立。

### 关联实体 (Related Entities)
- 前置依赖: [[entity/yyy]]
- 对立概念: [[entity/zzz]]
```

---

## 2. 论题综合网络 (synthesis/*.md)

综合卡是中观论题与知识图谱的枢纽（MOC - Map of Content）。它用于探讨 3 至 7 个实体交叉、碰撞、博弈时产生的系统性理论与架构取舍。

### Frontmatter 约束
```yaml
---
type: synthesis
topic: "论题主题（简练明确）"
entities:                # 关联的核心实体，刚性约束: 必须为 3 ~ 7 个之间
  - "[[entity/context-rot]]"
  - "[[entity/epistemic-drift]]"
  - "[[entity/retrieval-augmented-generation]]"
status: solid            # provisional | solid | contested | archived
updated: 2026-12-11
---
```

### 必须包含的正文结构
```markdown
# 论题名称

### 核心张力与权衡 (Core Tension & Trade-offs)
阐述这些实体交汇时不可调和的工程或理论冲突（例如：吞吐量 vs 精确度）。

### 交互动力学分析 (Interaction Dynamics)
详细剖析实体 A 是如何制约实体 B、或者实体 C 是如何诱发实体 A 的状态改变。

### 模式矩阵 / 方案对比 (Matrix & Comparative Analysis)
| 维度 | 方案 A ([[entity/xxx]]) | 方案 B ([[entity/yyy]]) |
| --- | --- | --- |
| 优势 | ... | ... |
| 代价 | ... | ... |

### 衍生原子推论 (Derived Conclusions)
- 见推论: [[conclusion/zzz]]
```

---

## 3. 原子推论 (conclusion/*.md)

结论卡是经过批判性审查后沉淀的高密度抗脆弱结论。必须遵循**“一文一主张”（Single Atomic Claim）**原则。

### Frontmatter 约束
```yaml
---
type: conclusion
claim: "原子化单一主张，不超过 35 个字"
status: solid            # provisional | solid | contested | archived
confidence: high-inference # fact (有基准实验证实) | high-inference (高度可信推论) | hypothesis (待验假说)
evidence_sources:        # 溯源反链，必须至少包含一个指向 raw/ 的行号凭证
  - "[[raw/sessions/2026-12-11-rag-vs-finetuning.md#L45-L78]]"
related_entities:        # 涉及的实体定义
  - "[[entity/context-rot]]"
falsification_condition: "陈述在何种具体条件发生变化时，此结论彻底失效"
strongest_dissent: "铁人辩护：反方立场的最强论据（Steel-man Argument）"
updated: 2026-12-11
---
```

### 必须包含的正文结构
```markdown
# 结论标题

### 核心主张声明 (Claim Statement)
用精炼、客观、明确的断言陈述结论本身。

### 论证链条 (Chain of Reasoning)
1. **经验现象 (Observation)**：来自原始会话或文献中的明确事实。
2. **机制演绎 (Deduction)**：结合相关实体的底层机理解析因果关联。
3. **备选解释排除 (Alternative Rejection)**：为何该现象不能由其他因素单独解释。

### 证伪条件与失效边界 (Falsification Boundary)
明确指出该主张的有效域。一旦超越此边界或前置假设变更，该推论自动退化为失效。

### 铁人反方论据 (Steel-man Counter-Argument)
客观记录反对此观点的最强反证与潜在漏洞，绝不自欺欺人。

### 采纳代价与代偿 (Cost & Trade-offs)
在工程落地中采纳该结论所必须承受的系统开销或认知代价。
```
