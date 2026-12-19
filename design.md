# design.md

## 这个库要回答什么

**传统游戏 AI 中那些关于固定任务、环境交互、感知的研究，对现代 Agent 开发有没有作用？哪些有用、怎么用、边界在哪？**

## 组织方式

- 沿用 YuHang-OpenLLMWiki 的「raw → entity → synthesis → conclusion」编译链。
- 每条 conclusion 必须挂 raw/ 证据反链，并写清 falsification_condition 与 strongest_dissent。
- 本库不是单纯收集论文；每个被收进来的概念都要求写清「对 Agent 的映射」与「适用边界/反模式」。
- 可运行代码放在 `projects/`，与卡片互相引用：卡片给判断，项目给实测证据。

## 当前认识论定位

- 已实证（本地实验级）：BT 执行骨架 + LLM plan/replan + 重试/回滚/抢占（agent-bt-loop-demo，32 checks PASS）。
- 已实证（交付级）：视频 → tier0 skill / PPT / 口播 MP4 / AI 小镇 demo（behavior-tree-llm-BV18BFKzDETh，verify_all 11/11 PASS）。
- 文献级（搜索摘要）：FSM/BT/GOAP/HTN/Utility/Smart Objects/AI Director/Storylets 的原始出处与分工。
- 待验证：大规模受控 benchmark（ReAct vs BT 骨架）、Smart Object 协议 RFC、Agent Director 算法。

## 维护原则

1. 先改 raw/ 证据，再改结论卡；不凭印象改 claim。
2. 新概念先查 canonical-terms.json，再决定新建或扩写。
3. 任何「最好/一定/证明」类断言必须有同句口径或标为 hypothesis。
4. 能力矩阵的分值是工程判断（high-inference），接受被后续 benchmark 推翻并写回。
