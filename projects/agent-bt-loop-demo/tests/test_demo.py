from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bt_agent.agent import BuildError, compile_tree, tree_spec_validate
from bt_agent.bt_core import Context, Runtime, Sequence, Action, Status
from demos import demo_math_tutor, demo_html_game, demo_interrupt_rollback

PASSED = []


def check(cond, label, detail=""):
    if not cond:
        raise AssertionError(f"{label}: {detail}")
    PASSED.append(label)
    print("PASS |", label, ("| " + detail) if detail else "")


def test_math():
    rep = demo_math_tutor.run(verbose=False)
    events = [e["event"] for e in rep.events]
    check(rep.finished, "math: finished")
    check(rep.blackboard.get("answer") == "20%", "math: answer 20%", str(rep.blackboard.get("answer")))
    check(events.count("retry_failed_attempt") == 2, "math: transient lookup retried twice", str(events))
    check(events.count("tick_exception") == 1, "math: calculator crash caught")
    check(rep.rollbacks == 1, "math: one rollback recorded")
    check(rep.llm_calls == 1, "math: LLM called once (plan only)", str(rep.llm_calls))
    check("tool_running" in events, "math: async Running observed across ticks")
    check(rep.action_calls["lookup_formula"] == 4, "math: rollback restarted sequence (lookup re-ran)", str(rep.action_calls))
    check(rep.blackboard.get("verified") is True, "math: answer verified")


def test_html_game():
    rep = demo_html_game.run(verbose=False)
    events = [e["event"] for e in rep.events]
    check(rep.finished, "html: finished")
    check(rep.replans == 1, "html: one hot-swap replan", str(rep.replans))
    check(rep.llm_calls == 2, "html: LLM called twice (initial + replan)", str(rep.llm_calls))
    check("test_failed" in events and "test_passed" in events, "html: test failed then passed")
    check("replan_requested" in events and "replan_applied" in events, "html: replan requested and hot-swap applied")
    artifact = Path(rep.blackboard.get("artifact"))
    check(artifact.exists(), "html: artifact exists", str(artifact))
    txt = artifact.read_text(encoding="utf-8")
    check('id="score"' in txt and "restart" in txt.lower() and "<canvas" in txt, "html: artifact has required elements")


def test_interrupt_and_rollback():
    r1 = demo_interrupt_rollback.demo_interrupt(verbose=False)
    check(r1["interrupted"] is True, "interrupt: handled")
    check(r1["scratch"] is None, "interrupt: scratch cleared")
    check(r1["ticks"] == 3, "interrupt: preempted at tick 3", str(r1["ticks"]))
    r2 = demo_interrupt_rollback.demo_bad_hot_swap_rollback(verbose=False)
    check(r2["rolled_back_ok"], "rollback: restored last_known_good + blackboard")
    check(r2["recovered"], "rollback: good tree resumed and finished")
    check(r2["rollbacks"] == 1, "rollback: counter == 1")


def test_compile_validation():
    actions = {"ok": lambda ctx: Status.SUCCESS}
    conditions = {"c": lambda ctx: True}
    bad_cases = [
        ({"type": "bogus"}, "unknown node type"),
        ({"type": "action", "name": "nope"}, "unknown action"),
        ({"type": "condition", "name": "nope"}, "unknown condition"),
        ({"type": "sequence", "children": []}, "empty children"),
    ]
    for spec, why in bad_cases:
        try:
            compile_tree(spec, actions, conditions)
            check(False, f"compile rejects: {why}")
        except BuildError:
            check(True, f"compile rejects: {why}")
    deep = {"type": "action", "name": "ok"}
    for _ in range(11):
        deep = {"type": "inverter", "child": deep}
    try:
        compile_tree(deep, actions, conditions)
        check(False, "compile rejects depth > 10")
    except BuildError:
        check(True, "compile rejects depth > 10")
    check(tree_spec_validate({"type": "sequence", "children": [{"type": "action", "name": "ok"}]}) == [], "tree_spec_validate ok")
    check(len(tree_spec_validate({"type": "nope"})) == 1, "tree_spec_validate catches unknown type")


def test_rollback_on_exception_restores_state():
    def boom(ctx: Context) -> Status:
        ctx.bb.set("x", 1)
        raise ValueError("boom")

    root = Sequence([Action("boom", boom)])
    rt = Runtime(root, initial_state={"x": 0})
    res = rt.tick()
    check(res.status == Status.FAILURE, "runtime: exception surfaces as FAILURE")
    check(rt.bb.get("x") == 0, "runtime: blackboard restored after exception", str(rt.bb.get("x")))
    check(rt.rollbacks == 1, "runtime: rollback counted")


def main():
    test_math()
    test_html_game()
    test_interrupt_and_rollback()
    test_compile_validation()
    test_rollback_on_exception_restores_state()
    print(f"TOTAL {len(PASSED)} checks PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
