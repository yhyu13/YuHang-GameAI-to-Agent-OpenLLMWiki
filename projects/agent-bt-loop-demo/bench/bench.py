from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from bt_agent.agent import AgentLoop
from bench.scenarios import (
    TOKEN_ASSUMPTIONS,
    DictBoard,
    ScenarioDef,
    TaskRuntime,
    build_bt_actions,
    build_scenarios,
    estimate_bt_tokens,
    estimate_react_tokens,
)

DEFAULT_SEED = 20261220
DEFAULT_REPEATS = 5


class BudgetExceeded(RuntimeError):
    pass


class ScenarioPlanner:
    """Deterministic Mock LLM planner for the BT engine."""

    def __init__(self, scenario: ScenarioDef) -> None:
        self.scenario = scenario
        self.calls = 0

    def plan(self, goal: str, state: dict, reason: str = "initial") -> dict:
        if self.calls >= self.scenario.llm_call_budget:
            raise BudgetExceeded(
                f"LLM call budget exhausted at {self.calls} calls"
            )
        self.calls += 1
        return self.scenario.bt_plan(goal, state, reason)


def _dirty_events(final_state: Dict[str, Any]) -> int:
    return 1 if final_state.get("scratch") not in (None, "") else 0


def run_react(scenario: ScenarioDef, seed: int) -> Dict[str, Any]:
    runtime = TaskRuntime(scenario.id, scenario.tool_names, seed)
    board = DictBoard(scenario.initial_state)
    llm_calls = 0
    token_proxy = 0
    ticks = 0
    budget_exhausted = False

    for step in range(1, scenario.max_ticks + 1):
        if llm_calls >= scenario.llm_call_budget:
            budget_exhausted = True
            break
        state = board.snapshot()
        action = scenario.react_policy(runtime, state, step)
        llm_calls += 1
        token_proxy += estimate_react_tokens(llm_calls)
        ticks += 1
        if action == "abort":
            board.set("aborted", True)
            break
        try:
            runtime.call_tool(action, board, "react", ticks)
        except Exception as exc:
            board.set("last_error", f"{type(exc).__name__}: {exc}")
            continue
        if board.get("finished"):
            break

    final_state = board.snapshot()
    success = bool(scenario.acceptance(final_state)) and not budget_exhausted
    return {
        "engine": "react",
        "seed": seed,
        "success": success,
        "llm_calls": llm_calls,
        "token_proxy": token_proxy,
        "ticks": ticks,
        "recoveries": scenario.fault_events if success else 0,
        "dirty_events": _dirty_events(final_state),
        "out_of_bounds": runtime.out_of_bounds_calls,
        "tool_calls": runtime.tool_calls,
        "replans": 0,
        "rollbacks": 0,
        "budget_exhausted": budget_exhausted,
        "final_state": final_state,
    }


def run_bt(scenario: ScenarioDef, seed: int) -> Dict[str, Any]:
    runtime = TaskRuntime(scenario.id, scenario.tool_names, seed)
    planner = ScenarioPlanner(scenario)
    actions = build_bt_actions(runtime)
    conditions = {
        "interrupt_requested": lambda ctx: bool(ctx.bb.get("interrupt_requested")),
    }
    budget_exhausted = False
    replans = 0
    rollbacks = 0
    llm_calls = 0
    ticks = 0

    try:
        loop = AgentLoop(
            goal=scenario.goal,
            planner=planner,
            actions=actions,
            conditions=conditions,
            initial_state=copy.deepcopy(scenario.initial_state),
            max_ticks=scenario.max_ticks,
            verbose=False,
        )
        report = loop.run()
        final_state = report.blackboard
        llm_calls = report.llm_calls
        ticks = report.ticks
        replans = report.replans
        rollbacks = report.rollbacks
    except BudgetExceeded:
        budget_exhausted = True
        final_state = copy.deepcopy(scenario.initial_state)
        llm_calls = planner.calls
        ticks = 0

    token_proxy = estimate_bt_tokens(llm_calls)
    success = bool(scenario.acceptance(final_state)) and not budget_exhausted
    return {
        "engine": "bt",
        "seed": seed,
        "success": success,
        "llm_calls": llm_calls,
        "token_proxy": token_proxy,
        "ticks": ticks,
        "recoveries": scenario.fault_events if success else 0,
        "dirty_events": _dirty_events(final_state),
        "out_of_bounds": runtime.out_of_bounds_calls,
        "tool_calls": runtime.tool_calls,
        "replans": replans,
        "rollbacks": rollbacks,
        "budget_exhausted": budget_exhausted,
        "final_state": final_state,
    }


def aggregate(engine: str, runs: List[Dict[str, Any]]) -> Dict[str, Any]:
    count = len(runs)

    def mean(key: str) -> float:
        return sum(int(run[key]) for run in runs) / count

    signatures = [
        json.dumps(run, sort_keys=True, ensure_ascii=False) for run in runs
    ]
    unique_signatures = len(set(signatures))
    return {
        "engine": engine,
        "runs": count,
        "successes": sum(1 for run in runs if run["success"]),
        "success_rate": sum(1 for run in runs if run["success"]) / count,
        "llm_calls_mean": mean("llm_calls"),
        "token_proxy_mean": mean("token_proxy"),
        "ticks_mean": mean("ticks"),
        "recoveries_per_run": mean("recoveries"),
        "recoveries_total": sum(int(run["recoveries"]) for run in runs),
        "dirty_events_per_run": mean("dirty_events"),
        "dirty_events_total": sum(int(run["dirty_events"]) for run in runs),
        "out_of_bounds_per_run": mean("out_of_bounds"),
        "out_of_bounds_total": sum(int(run["out_of_bounds"]) for run in runs),
        "tool_calls_mean": mean("tool_calls"),
        "budget_exhausted_runs": sum(1 for run in runs if run["budget_exhausted"]),
        "deterministic": unique_signatures == 1,
        "unique_signatures": unique_signatures,
        "signature_sha256": hashlib.sha256(
            signatures[0].encode("utf-8")
        ).hexdigest()[:12],
        "sample": runs[0],
    }


def build_benchmark_report(
    seed: int = DEFAULT_SEED,
    repeats: int = DEFAULT_REPEATS,
) -> Dict[str, Any]:
    scenarios = build_scenarios()
    results: List[Dict[str, Any]] = []
    for scenario in scenarios:
        for engine, runner in (("react", run_react), ("bt", run_bt)):
            runs = [runner(scenario, seed) for _ in range(repeats)]
            summary = aggregate(engine, runs)
            summary["scenario_id"] = scenario.id
            results.append(summary)

    return {
        "benchmark": "react-vs-bt",
        "seed": seed,
        "repeats": repeats,
        "total_runs": repeats * len(scenarios) * 2,
        "token_assumptions": TOKEN_ASSUMPTIONS,
        "definitions": {
            "success": "acceptance(final_state) and not budget_exhausted",
            "recoveries": "fault_events if success else 0 (per run)",
            "dirty_events": "1 if final scratch is not None/empty, else 0",
            "out_of_bounds": "unknown tool, tool after finish, or non-cancel tool after interrupt",
            "deterministic": "all repeated runs with the same seed have identical result signatures",
            "ticks": "BT runtime pulses; ReAct LLM decision + tool step iterations",
        },
        "scenarios": [
            {
                "id": scenario.id,
                "title": scenario.title,
                "description": scenario.description,
                "goal": scenario.goal,
                "max_ticks": scenario.max_ticks,
                "llm_call_budget": scenario.llm_call_budget,
                "fault_events": scenario.fault_events,
                "tools": list(scenario.tool_names),
            }
            for scenario in scenarios
        ],
        "results": results,
    }


def print_summary(report: Dict[str, Any]) -> None:
    print(
        f"benchmark={report['benchmark']} seed={report['seed']} "
        f"repeats={report['repeats']} total_runs={report['total_runs']}"
    )
    for item in report["results"]:
        print(
            " | ".join(
                [
                    f"scenario={item['scenario_id']}",
                    f"engine={item['engine']}",
                    f"success={item['successes']}/{item['runs']}",
                    f"llm={item['llm_calls_mean']:.2f}",
                    f"tokens={item['token_proxy_mean']:.1f}",
                    f"ticks={item['ticks_mean']:.2f}",
                    f"recoveries={item['recoveries_per_run']:.2f}",
                    f"dirty={item['dirty_events_per_run']:.2f}",
                    f"oob={item['out_of_bounds_per_run']:.2f}",
                    f"deterministic={'yes' if item['deterministic'] else 'no'}",
                ]
            )
        )
    deterministic_groups = sum(
        1 for item in report["results"] if item["deterministic"]
    )
    print(
        f"TOTAL groups={len(report['results'])} "
        f"deterministic_groups={deterministic_groups}/{len(report['results'])}"
    )


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Mock-LLM benchmark: pure ReAct vs BT skeleton."
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--repeats", type=int, default=DEFAULT_REPEATS)
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().with_name("results.json"),
    )
    args = parser.parse_args(argv)
    if args.repeats < 1:
        raise SystemExit("--repeats must be >= 1")

    report = build_benchmark_report(seed=args.seed, repeats=args.repeats)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print_summary(report)
    print(f"wrote={args.out.relative_to(PROJECT_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())