from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from bench.bench import build_benchmark_report

PASSED = []


def check(cond, label, detail=""):
    if not cond:
        raise AssertionError(f"{label}: {detail}")
    PASSED.append(label)
    print("PASS |", label, ("| " + detail) if detail else "")


def main():
    report = build_benchmark_report(seed=20261220, repeats=2)
    by_key = {
        (item["scenario_id"], item["engine"]): item for item in report["results"]
    }
    check(len(report["scenarios"]) == 7, "seven scenarios defined")
    check(len(report["results"]) == 14, "fourteen scenario-engine cells")
    check(
        all(item["deterministic"] for item in report["results"]),
        "all groups deterministic across repeats",
    )
    check(
        all(item["unique_signatures"] == 1 for item in report["results"]),
        "each group has one unique signature",
    )

    happy_react = by_key[("happy_path", "react")]
    happy_bt = by_key[("happy_path", "bt")]
    check(happy_react["success_rate"] == 1.0, "happy: react succeeds")
    check(happy_bt["success_rate"] == 1.0, "happy: bt succeeds")
    check(happy_react["llm_calls_mean"] == 4.0, "happy: react 4 LLM calls")
    check(happy_bt["llm_calls_mean"] == 1.0, "happy: bt 1 LLM call")

    transient_react = by_key[("transient_tool_failure", "react")]
    transient_bt = by_key[("transient_tool_failure", "bt")]
    check(transient_react["success_rate"] == 1.0, "transient: react recovers")
    check(transient_bt["success_rate"] == 1.0, "transient: bt recovers")
    check(
        transient_react["llm_calls_mean"] == 6.0,
        "transient: react needs 6 LLM steps",
        str(transient_react["llm_calls_mean"]),
    )
    check(
        transient_bt["llm_calls_mean"] == 1.0,
        "transient: bt 1 LLM call",
        str(transient_bt["llm_calls_mean"]),
    )

    crash_react = by_key[("tool_crash", "react")]
    crash_bt = by_key[("tool_crash", "bt")]
    check(crash_bt["success_rate"] == 1.0, "crash: bt rolls back and succeeds")
    check(crash_bt["dirty_events_total"] == 0, "crash: bt leaves no dirty state")
    check(crash_bt["sample"]["rollbacks"] == 1, "crash: bt records one rollback")
    check(crash_react["success_rate"] == 0.0, "crash: react fails clean acceptance")
    check(crash_react["dirty_events_total"] == 2, "crash: react leaves dirty state")

    test_react = by_key[("test_failure_replan", "react")]
    test_bt = by_key[("test_failure_replan", "bt")]
    check(test_react["success_rate"] == 1.0, "test-failure: react patches and passes")
    check(test_bt["success_rate"] == 1.0, "test-failure: bt replans and passes")
    check(test_bt["sample"]["replans"] == 1, "test-failure: bt one hot-swap replan")

    interrupt_react = by_key[("user_interrupt_preemption", "react")]
    interrupt_bt = by_key[("user_interrupt_preemption", "bt")]
    check(interrupt_react["success_rate"] == 1.0, "interrupt: react stops reactively")
    check(interrupt_bt["success_rate"] == 1.0, "interrupt: bt preempts cleanly")
    check(
        interrupt_bt["llm_calls_mean"] < interrupt_react["llm_calls_mean"],
        "interrupt: bt uses fewer LLM calls",
    )

    long_react = by_key[("long_loop_budget", "react")]
    long_bt = by_key[("long_loop_budget", "bt")]
    check(long_bt["success_rate"] == 1.0, "long-loop: bt completes within budget")
    check(long_react["success_rate"] == 0.0, "long-loop: react exhausts LLM budget")
    check(
        long_react["budget_exhausted_runs"] == 2,
        "long-loop: react budget exhaustion recorded",
    )

    persistent_react = by_key[("persistent_tool_failure", "react")]
    persistent_bt = by_key[("persistent_tool_failure", "bt")]
    check(persistent_react["success_rate"] == 1.0, "persistent: react falls back")
    check(persistent_bt["success_rate"] == 1.0, "persistent: bt falls back")
    check(
        persistent_bt["llm_calls_mean"] < persistent_react["llm_calls_mean"],
        "persistent: bt uses fewer LLM calls",
    )

    print(f"TOTAL {len(PASSED)} checks PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())