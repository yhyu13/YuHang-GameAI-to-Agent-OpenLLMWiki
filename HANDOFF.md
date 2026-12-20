# HANDOFF - Game AI → Agent OpenLLMWiki

日期：2026-12-19

## 当前状态

- 知识库脚手架已建立（沿用 YuHang-OpenLLMWiki 模板：raw/entity/synthesis/conclusion + bin/wiki-lint）。
- 14 张 entity、4 篇 synthesis、5 条 conclusion、3 份 raw 证据、Deep Research 报告、workbench.html、2 个 projects、3 个 roles。
- 本次会话历史产物（behavior-tree-llm-BV18BFKzDETh 与 agent-bt-loop-demo）已整理进 `projects/`（大体积渲染帧/音频/原片/成片 mp4 已按仓库体积裁剪，成片以 reel/out/README.md 链接说明替代；保留完整文档/技能/PPT/demo/可复现口播源）。
- 已完成验证：npm run lint PASS（0 error 0 warning）；projects/agent-bt-loop-demo tests 32 checks PASS；behavior-tree-llm 项目 verify_all 11/11 PASS（含容量分；无 YH_KB_SKILLS 时 9/9 + 2 SKIP）。

## 已完成（2026-12-20 子代理并行交付）
- 受控 benchmark：reports/benchmark-react-vs-bt.md（70 次运行；BT 35/35，ReAct 25/35；LLM 调用 40 vs 175）。
- Smart Object 协议 RFC：reports/smart-object-agent-protocol-rfc.md + projects/agent-bt-loop-demo/protocol/（15 checks PASS）。
- Agent Director 设计：reports/agent-director-design.md + projects/agent-bt-loop-demo/director/（12/12 PASS，72 行回放 JSONL）；真实 AgentLoop 集成适配器 director/agent_director_adapter.py + tests/test_director_adapter.py（20 checks PASS；含 switch_strategy→真实 replan）。
- README 加入实测图表（reports/figures/*.svg）、benchmark/能力矩阵证据链接。

## 未完成 / 下一步（按优先级）
1. 全文核验：当前外部来源是搜索摘要级；下一轮抓取关键原文（GDC 论文、UE 文档、arXiv 论文）补齐引用页码。
2. 原术语确认：用户提到 GTOS / GAOS，已在报告中注明近似 GOAP/GAS/Utility/HTN，待确认是否另有所指。
3. 把 bench 扩展到真实 LLM 采样对照；补齐 Director 的真实 latency/token 计量。

## 入口
- 总览：README.md
- 报告：reports/deep-research-game-ai-for-agents.md、reports/benchmark-react-vs-bt.md、reports/smart-object-agent-protocol-rfc.md、reports/agent-director-design.md
- 交互总览：reports/workbench.html、reports/agent-ai-technique-matrix.html
- 概念与结论：entity/、synthesis/、conclusion/
- 项目：projects/README.md
