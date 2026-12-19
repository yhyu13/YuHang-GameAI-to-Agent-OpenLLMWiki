# 研究员（Deep Research）执行清单

- 目标：扩展/校准「传统游戏 AI → Agent」的证据，不写无来源断言。
- 步骤：
  1. 检索并记录来源到 `raw/documents/YYYY-MM-DD-*.md`，标注检索工具、日期与核验级别（搜索摘要/文档/论文/本地实测）。
  2. 新概念先在 `canonical-terms.json` 查重，再建/扩 `entity/` 卡。
  3. 交叉 3–7 个实体写 `synthesis/`，结论写入 `conclusion/`（含 falsification_condition 与 strongest_dissent）。
  4. 跑 `npm run lint`，0 error。
- 红线：不把搜索摘要写成已验证事实；不修改 raw/ 已入库文件；不编造 benchmark 数字。
