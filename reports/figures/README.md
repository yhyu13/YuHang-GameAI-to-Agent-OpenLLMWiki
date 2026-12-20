# reports/figures/

本目录图表均由 projects/agent-bt-loop-demo/bench/make_charts.py 从 bench/results.json 与能力矩阵数据确定性生成（matplotlib，SVG）。

- benchmark_success_rate.svg：ReAct vs BT 骨架在 7 场景的通过率（70 次运行）。
- benchmark_cost.svg：35 次运行总 LLM 调用 / token proxy 与各场景平均 LLM 调用。
- capability_matrix_fit.svg：13 场景 BT 骨架适配度（工程判断 + benchmark 证据）。

重新生成：python projects/agent-bt-loop-demo/bench/make_charts.py
