# -*- coding: utf-8 -*-
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from director.agent_director_adapter import (
    AlwaysFailPlanner,
    DirectedAgentLoop,
    DirectorConfig,
    HealthyPlanner,
    build_healthy_actions,
    build_stubborn_actions,
)

PASSED = []


def check(cond, label, detail=""):
    if not cond:
        raise AssertionError(f"{label}: {detail}")
    PASSED.append(label)
    print("PASS |", label, ("| " + detail) if detail else "")


def test_healthy():
    loop = DirectedAgentLoop(
        goal="healthy one-step task",
        planner=HealthyPlanner(),
        actions=build_healthy_actions(),
        max_ticks=10,
    )
    res = loop.run()
    check(res.finished, "healthy: finished via real AgentLoop", f"ticks={res.ticks}")
    check(res.stopped_by is None, "healthy: not stopped by director")
    check(len(res.directives) == 0, "healthy: no directives emitted", str(len(res.directives)))
    check(res.llm_calls == 1, "healthy: LLM called once", str(res.llm_calls))
    check(res.final_level == 0, "healthy: director stays level 0", str(res.final_level))


def test_stubborn_blocker():
    cfg = DirectorConfig(
        budget_hard_cap=0.55,
        signal_debounce=1,
    )
    planner = AlwaysFailPlanner()
    loop = DirectedAgentLoop(
        goal="stubborn blocker task",
        planner=planner,
        actions=build_stubborn_actions(),
        max_ticks=30,
        token_limit=1800.0,
        director_config=cfg,
    )
    res = loop.run()
    actions = [d.get("action") for d in res.directives]
    check(res.stopped_by in ("pause_escalate", "abort"), "stubborn: director escalates/stops", str(res.stopped_by))
    check(not res.finished, "stubborn: task did not finish (blocked)")
    check(len(res.directives) >= 1, "stubborn: at least one directive emitted", str(actions))
    check(any(a in actions for a in ("switch_strategy", "reflect", "degrade_resources", "compress_context")),
          "stubborn: intermediate mitigation attempted", str(actions))
    check(isinstance(res.escalation, dict), "stubborn: escalation packet present")
    check(res.final_level >= 1, "stubborn: director level advanced", str(res.final_level))
    check(res.ticks <= 30, "stubborn: bounded by max_ticks", str(res.ticks))
    return res


def test_determinism():
    def run_once():
        cfg = DirectorConfig(budget_hard_cap=0.55, signal_debounce=1)
        loop = DirectedAgentLoop(
            goal="stubborn blocker task",
            planner=AlwaysFailPlanner(),
            actions=build_stubborn_actions(),
            max_ticks=30,
            token_limit=1800.0,
            director_config=cfg,
        )
        return loop.run()

    r1, r2 = run_once(), run_once()
    check(r1.ticks == r2.ticks, "determinism: same ticks", f"{r1.ticks} vs {r2.ticks}")
    check([d["action"] for d in r1.directives] == [d["action"] for d in r2.directives],
          "determinism: same directive sequence")
    check(len(r1.director_events) == len(r2.director_events), "determinism: same event count",
          f"{len(r1.director_events)}")



def test_strategy_switch_replan():
    cfg = DirectorConfig(
        fail_caution=0.05,
        fail_pressure=0.10,
        fail_exit=0.04,
        stagnation_crisis=2,
        signal_debounce=1,
        budget_hard_cap=0.95,
    )
    planner = AlwaysFailPlanner()
    loop = DirectedAgentLoop(
        goal="stubborn blocker with strategy switch",
        planner=planner,
        actions=build_stubborn_actions(),
        max_ticks=25,
        token_limit=200000.0,
        director_config=cfg,
    )
    res = loop.run()
    actions = [d.get("action") for d in res.directives]
    check("reflect" in actions, "switch: reflect emitted before switch", str(actions))
    check("switch_strategy" in actions, "switch: switch_strategy emitted", str(actions))
    check(res.plan_version >= 2, "switch: replan applied (plan_version bumped)", str(res.plan_version))
    check(any(r == "director:switch_strategy" for r in planner.reasons),
          "switch: planner called with director:switch_strategy", str(planner.reasons[:6]))
    check(res.stopped_by in ("pause_escalate", "abort", None), "switch: bounded termination", str(res.stopped_by))

def main():
    test_healthy()
    test_stubborn_blocker()
    test_strategy_switch_replan()
    test_determinism()
    print(f"TOTAL {len(PASSED)} checks PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
