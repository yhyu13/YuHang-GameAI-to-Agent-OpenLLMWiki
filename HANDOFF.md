# HANDOFF - Game AI → Agent OpenLLMWiki

日期：2026-12-19

## 当前状态

- 知识库脚手架已建立（沿用 YuHang-OpenLLMWiki 模板：raw/entity/synthesis/conclusion + bin/wiki-lint）。
- 14 张 entity、4 篇 synthesis、5 条 conclusion、3 份 raw 证据、Deep Research 报告、workbench.html、2 个 projects、3 个 roles。
- 本次会话历史产物（behavior-tree-llm-BV18BFKzDETh 与 agent-bt-loop-demo）已整理进 `projects/`（大体积渲染帧/音频/原片/成片 mp4 已按仓库体积裁剪，成片以 reel/out/README.md 链接说明替代；保留完整文档/技能/PPT/demo/可复现口播源）。
- 已完成验证：npm run lint PASS（0 error 0 warning）；projects/agent-bt-loop-demo tests 32 checks PASS；behavior-tree-llm 项目 verify_all 11/11 PASS（含容量分；无 YH_KB_SKILLS 时 9/9 + 2 SKIP）。

## 未完成 / 下一步（按优先级）

1. **受控 benchmark**：同一组多工具任务，对比纯 ReAct loop 与 BT 骨架（含 retry/rollback/preempt）的成功率、token 成本、恢复时间；产出 `reports/benchmark-react-vs-bt.md`。
2. **Smart Object 协议草案**：对比 MCP tool schema，补充 precondition/effect/lease 字段最小规范；写成一页 RFC 并加测试样例。
3. **Agent Director 设计**：预算/token/重试/升级用户策略的可解释算法与回放格式。
4. **全文核验**：当前外部来源是搜索摘要级（已标注）；下一轮抓取关键原文（GDC 论文、UE 文档、arXiv 论文）补齐引用页码。
5. **原术语确认**：用户提到 "GTOS / GAOS"，已在报告中注明近似 GOAP/GAS/Utility/HTN，待确认是否另有所指。

## 入口

- 总览：`README.md`
- 报告：`reports/deep-research-game-ai-for-agents.md`
- 交互总览：`reports/workbench.html`
- 概念与结论：`entity/`、`synthesis/`、`conclusion/`
- 项目：`projects/README.md`
