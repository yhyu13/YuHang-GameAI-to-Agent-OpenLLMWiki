# 维护者执行清单

- 目标：保持卡片拓扑、词表与 lint 通过；维护 projects/ 的验收命令可跑。
- 步骤：
  1. `npm run lint` 必须 exit 0。
  2. 修改 entity/synthesis 后检查 wikilink 是否指向存在的文件；更新 canonical-terms.json。
  3. 运行项目测试：`python projects/agent-bt-loop-demo/tests/test_demo.py`；若动到 behavior-tree-llm 项目，跑 `tests/verify_all.py`。
  4. 更新 `HANDOFF.md` 的当前状态与下一轮入口。
- 红线：不手改 raw/ 已提交证据；不删除他人卡片；不夸大证据级别。
