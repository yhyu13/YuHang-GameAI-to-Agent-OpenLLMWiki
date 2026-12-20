# -*- coding: utf-8 -*-
"""Generate SVG charts for the README / docs from bench/results.json and capability matrix data."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # repo root
FIG_DIR = ROOT / "reports" / "figures"
RESULTS = HERE / "results.json"

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

C_BT = "#2f855a"
C_REACT = "#c05621"
C_GRID = "#d9d9d9"


def load_results():
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    rows = data["results"]
    scen = {}
    for r in rows:
        sid = r["scenario_id"]
        scen.setdefault(sid, {})[r["engine"]] = r
    order = [s["id"] for s in data["scenarios"]]
    return data, order, scen


SCEN_LABELS = {
    "happy_path": "成功路径",
    "transient_tool_failure": "瞬时工具失败",
    "tool_crash": "工具崩溃/脏状态",
    "test_failure_replan": "测试失败重规划",
    "user_interrupt_preemption": "用户中断抢占",
    "long_loop_budget": "长循环/LLM预算",
    "persistent_tool_failure": "持续工具失败",
}


def chart_success(order, scen):
    labels = [SCEN_LABELS.get(s, s) for s in order]
    bt = [scen[s]["bt"]["success_rate"] * 100 for s in order]
    re_ = [scen[s]["react"]["success_rate"] * 100 for s in order]
    x = range(len(order))
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=120)
    w = 0.38
    b1 = ax.bar([i - w / 2 for i in x], bt, width=w, label="BT 骨架", color=C_BT)
    b2 = ax.bar([i + w / 2 for i in x], re_, width=w, label="纯 ReAct", color=C_REACT)
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax.annotate(f"{h:.0f}%", xy=(bar.get_x() + bar.get_width() / 2, h),
                        xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, 112)
    ax.set_ylabel("任务通过率 (%)")
    ax.set_title("ReAct vs BT 骨架：各场景任务通过率（7 场景 × 5 次，共 70 次运行）", fontsize=11)
    ax.axhline(100, color=C_GRID, lw=0.8, ls="--")
    ax.legend(loc="lower right", fontsize=8, ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color=C_GRID, alpha=0.5, lw=0.6)
    fig.tight_layout()
    out = FIG_DIR / "benchmark_success_rate.svg"
    fig.savefig(out)
    plt.close(fig)
    return out


def chart_cost(order, scen):
    bt_llm = sum(scen[s]["bt"]["llm_calls_mean"] * 5 for s in order)
    re_llm = sum(scen[s]["react"]["llm_calls_mean"] * 5 for s in order)
    bt_tok = sum(scen[s]["bt"]["token_proxy_mean"] * 5 for s in order)
    re_tok = sum(scen[s]["react"]["token_proxy_mean"] * 5 for s in order)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=120, gridspec_kw={"width_ratios": [1, 1.5]})
    ax = axes[0]
    cats = ["LLM 调用总数", "Token proxy (估算)"]
    vals = [[bt_llm, bt_tok], [re_llm, re_tok]]
    x = [0, 1]
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in x], [bt_llm, bt_tok], width=w, color=C_BT, label="BT 骨架")
    b2 = ax.bar([i + w / 2 for i in x], [re_llm, re_tok], width=w, color=C_REACT, label="纯 ReAct")
    for bars in (b1, b2):
        for bar in bars:
            ax.annotate(f"{bar.get_height():,.0f}", xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(cats, fontsize=9)
    ax.set_title("35 次运行总消耗", fontsize=10)
    ax.legend(fontsize=7, loc="upper right")
    ax.grid(axis="y", color=C_GRID, alpha=0.5, lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)

    ax2 = axes[1]
    labels = [SCEN_LABELS.get(s, s) for s in order]
    bt_c = [scen[s]["bt"]["llm_calls_mean"] for s in order]
    re_c = [scen[s]["react"]["llm_calls_mean"] for s in order]
    x2 = range(len(order))
    ax2.bar([i - w / 2 for i in x2], bt_c, width=w, color=C_BT, label="BT")
    ax2.bar([i + w / 2 for i in x2], re_c, width=w, color=C_REACT, label="ReAct")
    ax2.set_xticks(list(x2))
    ax2.set_xticklabels(labels, fontsize=7.5, rotation=18, ha="right")
    ax2.set_ylabel("平均 LLM 调用/运行")
    ax2.set_title("各场景平均 LLM 调用次数", fontsize=10)
    ax2.legend(fontsize=7)
    ax2.grid(axis="y", color=C_GRID, alpha=0.5, lw=0.6)
    ax2.spines[["top", "right"]].set_visible(False)
    fig.suptitle("成本对比（同一 Mock LLM 假设；token 为估算非实测计费）", fontsize=11)
    fig.tight_layout()
    out = FIG_DIR / "benchmark_cost.svg"
    fig.savefig(out)
    plt.close(fig)
    return out


CAPABILITY_ROWS = [
    ("长任务研究/每日简报", 9.0),
    ("代码/HTML 开发 loop", 9.0),
    ("浏览器自动化/比价下单", 9.0),
    ("实时游戏 NPC（原片场景）", 10.0),
    ("客服/教务多轮流程", 8.5),
    ("旅行/日程规划", 8.0),
    ("数学辅导 personal agent", 6.0),
    ("开放研究/大仓库重构", 5.0),
    ("固定审批流/DAG", 4.0),
    ("Single HTML 一次性小游戏", 3.0),
    ("纯数学证明/探索性建模", 3.0),
    ("创意写作/头脑风暴/聊天", 1.0),
    ("单次翻译/事实问答/分类", 1.0),
]


def chart_matrix():
    rows = sorted(CAPABILITY_ROWS, key=lambda r: r[1])
    labels = [r[0] for r in rows]
    vals = [r[1] for r in rows]
    colors = [C_BT if v >= 8 else ("#d69e2e" if v >= 5 else "#c53030") for v in vals]
    fig, ax = plt.subplots(figsize=(9.5, 5.6), dpi=120)
    bars = ax.barh(range(len(vals)), vals, color=colors)
    for i, (b, v) in enumerate(zip(bars, vals)):
        ax.text(v + 0.15, i, f"{v:g}/10", va="center", fontsize=8)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xlim(0, 11.2)
    ax.set_xlabel("BT 骨架适配度 (0–10，工程判断 + benchmark 支撑)")
    ax.set_title("能力矩阵：哪些任务最适合 / 最不适合用 BT 骨架做 Agent Loop", fontsize=11)
    ax.grid(axis="x", color=C_GRID, alpha=0.5, lw=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = FIG_DIR / "capability_matrix_fit.svg"
    fig.savefig(out)
    plt.close(fig)
    return out


def main():
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    data, order, scen = load_results()
    outs = [chart_success(order, scen), chart_cost(order, scen), chart_matrix()]
    for p in outs:
        print(p, p.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
