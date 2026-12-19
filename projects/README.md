# projects/

本仓库收录本次会话的两个可运行项目：

## agent-bt-loop-demo/

最小可移植行为树内核 + AgentLoop 演示：
- 入口：`agent-bt-loop-demo/README.md`、`agent-bt-loop-demo/CAPABILITY_MATRIX.md`
- 内核：`agent-bt-loop-demo/bt_agent/bt_core.py`、`agent.py`
- 场景：数学辅导 / single HTML 小游戏 / 中断与回滚
- 跑测试：`python agent-bt-loop-demo/tests/test_demo.py` → 32 checks PASS
- 可视化报告：`agent-bt-loop-demo/out/trace-report.html`

## behavior-tree-llm-BV18BFKzDETh/

从前一视频 BV18BFKzDETh 到完整交付：
- 入口：`behavior-tree-llm-BV18BFKzDETh/README.md`
- 文档：`docs/`（调研、spec、评审、handoff 手册）
- 技能：`skill/game-ai-behavior-tree-llm/`（tier0，容量分 10.0）
- 课件：`ppt/deck.pptx` + 预览图
- 口播片：`reel/out/README.md（成片不入库，链接说明）`（244.37 秒 1080p）
- Demo：`demo/index.html`（AI 小镇×宝可梦馆主）
- Workbench：`workbench/index.html`
- 测试：`tests/verify_all.py`（11/11 PASS）

注：为控制公开仓库体积，已省略 10GB+ 的渲染帧目录、分段音频与原始视频文件 source.mp4；文档、脚本、成片 mp4 与产物均已保留。
