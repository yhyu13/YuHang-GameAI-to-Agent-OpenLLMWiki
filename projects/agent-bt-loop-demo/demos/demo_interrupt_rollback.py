from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bt_agent.agent import compile_tree
from bt_agent.bt_core import Action, Condition, Context, Runtime, Selector, Sequence, Status


def demo_interrupt(verbose: bool = True):
    state = {"research_ticks": 0}

    def long_research(ctx: Context) -> Status:
        state["research_ticks"] += 1
        ctx.bb.set("scratch", "partial draft " + str(state["research_ticks"]))
        ctx.bb.set("progress", state["research_ticks"] * 33)
        if state["research_ticks"] < 5:
            ctx.event("tool_running", tool="long_research", progress=ctx.bb.get("progress"))
            return Status.RUNNING
        ctx.bb.set("finished", True)
        ctx.event("research_done", progress=100)
        return Status.SUCCESS

    def finish(ctx: Context) -> Status:
        ctx.bb.set("finished", True)
        return Status.SUCCESS

    def handle_interrupt(ctx: Context) -> Status:
        ctx.bb.set("scratch", None)
        ctx.bb.set("interrupted", True)
        ctx.bb.set("finished", True)
        ctx.event("interrupt_handled", note="cancelled long task and cleared scratch state")
        return Status.SUCCESS

    actions = {
        "long_research": long_research,
        "finish": finish,
        "handle_interrupt": handle_interrupt,
    }
    conditions = {"interrupt_requested": lambda ctx: bool(ctx.bb.get("interrupt_requested"))}

    spec = {
        "type": "selector",
        "name": "root",
        "children": [
            {
                "type": "sequence",
                "name": "user_interrupt",
                "children": [
                    {"type": "condition", "name": "interrupt_requested"},
                    {"type": "action", "name": "handle_interrupt"},
                ],
            },
            {
                "type": "sequence",
                "name": "main_task",
                "children": [
                    {"type": "action", "name": "long_research"},
                    {"type": "action", "name": "finish"},
                ],
            },
        ],
    }
    root = compile_tree(spec, actions, conditions)
    rt = Runtime(root)
    log = []
    for i in range(4):
        if i == 2:
            rt.bb.set("interrupt_requested", True)
            log.append(f"  [user] sends STOP before tick {i + 1}")
        res = rt.tick()
        for ev in res.events:
            log.append(f"  [tick {res.tick}] event: {ev['event']} { {k: v for k, v in ev.items() if k not in ('tick', 'event')} }")
        if rt.bb.get("finished"):
            break
    if verbose:
        print("== Interrupt demo ==")
        for ln in log:
            print(ln)
        print("  interrupted:", rt.bb.get("interrupted"), "| finished:", rt.bb.get("finished"),
              "| scratch:", rt.bb.get("scratch"), "| ticks:", rt.tick_count)
    return {"interrupted": bool(rt.bb.get("interrupted")), "scratch": rt.bb.get("scratch"), "ticks": rt.tick_count, "log": log}


def demo_bad_hot_swap_rollback(verbose: bool = True):
    log = []

    def good_work(ctx: Context) -> Status:
        ctx.bb.set("good_progress", 50)
        return Status.SUCCESS

    def finish(ctx: Context) -> Status:
        ctx.bb.set("finished", True)
        ctx.event("good_tree_delivered")
        return Status.SUCCESS

    def crashy(ctx: Context) -> Status:
        ctx.bb.set("good_progress", 999)
        ctx.bb.set("dirty_key", "should not survive")
        raise RuntimeError("bad plan tool crashed")

    good_spec = {
        "type": "sequence",
        "name": "good",
        "children": [{"type": "action", "name": "good_work"}, {"type": "action", "name": "finish"}],
    }
    bad_spec = {
        "type": "sequence",
        "name": "bad",
        "children": [{"type": "action", "name": "crashy"}, {"type": "action", "name": "finish"}],
    }
    actions = {"good_work": good_work, "finish": finish, "crashy": crashy}
    rt = Runtime(compile_tree(good_spec, actions, {}))
    log.append(f"  [tick {rt.tick_count}] start with good tree")

    # LLM emits a new plan; hot swap installs it (old tree saved as last_known_good)
    rt.hot_swap(compile_tree(bad_spec, actions, {}))
    log.append("  [hot-swap] plan v2 installed (contains crashy tool)")
    res = rt.tick()
    for ev in res.events:
        log.append(f"  [tick {res.tick}] event: {ev['event']} { {k: v for k, v in ev.items() if k not in ('tick', 'event')} }")
    rolled_back_ok = (rt.rollbacks == 1 and rt.bb.get("dirty_key") is None
                      and rt.bb.get("good_progress") is None and rt.root.name == "good")

    res2 = rt.tick()
    for ev in res2.events:
        log.append(f"  [tick {res2.tick}] event: {ev['event']} { {k: v for k, v in ev.items() if k not in ('tick', 'event')} }")
    recovered = bool(rt.bb.get("finished"))
    if verbose:
        print("== Bad hot-swap rollback demo ==")
        for ln in log:
            print(ln)
        print("  rollbacks:", rt.rollbacks, "| root restored:", rt.root.name, "| dirty_key cleared:",
              rt.bb.get("dirty_key") is None, "| recovered:", recovered)
    return {"rolled_back_ok": rolled_back_ok, "recovered": recovered, "rollbacks": rt.rollbacks, "log": log}


if __name__ == "__main__":
    r1 = demo_interrupt(True)
    r2 = demo_bad_hot_swap_rollback(True)
    assert r1["interrupted"] and r1["scratch"] is None
    assert r2["rolled_back_ok"] and r2["recovered"]
