# 产品负责人 · 执行清单

## 你负责什么
把「用户原始诉求」和「已交付方案」对齐，确认边界与风险，决定是否对外交付/继续投入。

## 先看（按顺序，约 15 分钟）
1. `docs/handoff/PRODUCT_MANUAL.md` 第 1–3 节：结论、需求→方案对照、三层架构。
2. `workbench/index.html`：看 spec 要解决什么、依赖图、任务完成度与阻塞。
3. `ppt/preview/`：翻一遍 14 页课件预览图。

## 要做的确认项
- [ ] 需求清单里每一条都有产物落点（对照 PRODUCT_MANUAL 第 2 节）。
- [ ] 认可「原片 = 行为树内核；LLM/Jev 是延伸设计」的诚实边界。
- [ ] 看 `docs/ACCEPTANCE.md` 的实测命令输出，确认验收不是口头描述。
- [ ] 看 `docs/reviews/COUNCIL_SUMMARY.md` 的评审结论与剩余 P2。
- [ ] 决定：直接交付 / 先补某条 P2 / 安排下一迭代（如接真实 LLM 或引擎）。

## 怎么确认完成
在项目根目录跑 `python tests/verify_all.py` 应全部 PASS；打开 `workbench/index.html` 进度为最终态。

## 卡住找谁
- 技术/实现问题 → `docs/handoff/TECHNICAL_MANUAL.md` 或演示工程师。
- 内容/课件 → 内容制作角色。
- 技能库/评分 → 技能库维护角色。
