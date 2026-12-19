from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bt_agent.agent import AgentLoop
from bt_agent.bt_core import Context, Status


class MathTutorPlanner:
    """Deterministic stand-in for an LLM planner: emits plan JSON, not free text."""

    def plan(self, goal: str, state: dict, reason: str = "initial") -> dict:
        if reason == "initial":
            return {
                "type": "selector",
                "name": "root",
                "children": [
                    {
                        "type": "sequence",
                        "name": "solve_math",
                        "children": [
                            {
                                "type": "retry",
                                "name": "retry_lookup",
                                "max_attempts": 3,
                                "child": {"type": "action", "name": "lookup_formula"},
                            },
                            {"type": "action", "name": "calculate"},
                            {"type": "action", "name": "verify_answer"},
                            {"type": "action", "name": "respond"},
                        ],
                    }
                ],
            }
        return {
            "type": "sequence",
            "name": "fallback",
            "children": [
                {"type": "action", "name": "respond_error"},
            ],
        }


def build_actions():
    stats = {
        "lookup_calls": 0,
        "calc_calls": 0,
        "calc_pending": 0,
        "calc_crashed_once": False,
    }

    def lookup_formula(ctx: Context) -> Status:
        stats["lookup_calls"] += 1
        if stats["lookup_calls"] <= 2:
            ctx.event("tool_transient_error", tool="lookup_formula", attempt=stats["lookup_calls"])
            return Status.FAILURE
        ctx.bb.set("formula", "area = length * width; 新面积 = 1.2*length*width")
        ctx.event("tool_ok", tool="lookup_formula", note="found formula")
        return Status.SUCCESS

    def calculate(ctx: Context) -> Status:
        stats["calc_calls"] += 1
        if not stats["calc_crashed_once"]:
            stats["calc_crashed_once"] = True
            ctx.bb.set("scratch", "dirty")
            ctx.bb.set("formula", "corrupted")  # real mutation before crash
            raise RuntimeError("calculator backend crashed mid-compute")
        if stats["calc_pending"] == 0:
            stats["calc_pending"] = 1
            ctx.event("tool_running", tool="calculate", note="async compute started")
            return Status.RUNNING
        stats["calc_pending"] = 0
        ctx.bb.set("answer", "20%")
        ctx.bb.set("calc_detail", "原面积 84，新面积 100.8，增加 16.8/84 = 20%")
        ctx.event("tool_ok", tool="calculate", answer="20%")
        return Status.SUCCESS

    def verify_answer(ctx: Context) -> Status:
        answer = ctx.bb.get("answer")
        if answer != "20%":
            ctx.event("verify_failed", got=answer)
            return Status.FAILURE
        ctx.bb.set("verified", True)
        ctx.event("tool_ok", tool="verify_answer", note="consistent")
        return Status.SUCCESS

    def respond(ctx: Context) -> Status:
        ctx.bb.set("response", "长增加 20% 后，面积增加 20%（原面积 84 → 新面积 100.8）。")
        ctx.bb.set("finished", True)
        ctx.event("delivered", channel="chat")
        return Status.SUCCESS

    def respond_error(ctx: Context) -> Status:
        ctx.bb.set("response", "抱歉，计算过程出错，请稍后重试。")
        ctx.bb.set("finished", True)
        return Status.SUCCESS

    actions = {
        "lookup_formula": lookup_formula,
        "calculate": calculate,
        "verify_answer": verify_answer,
        "respond": respond,
        "respond_error": respond_error,
    }
    return actions, stats


def run(verbose: bool = True):
    actions, stats = build_actions()
    loop = AgentLoop(
        goal="学生问：长方形长 12、宽 7，长增加 20% 后面积增加百分之几？",
        planner=MathTutorPlanner(),
        actions=actions,
        conditions={},
        initial_state={"student": "初中二年级", "subject": "math"},
        max_ticks=20,
        verbose=verbose,
    )
    report = loop.run()
    if verbose:
        print("== MathTutor report ==")
        print("finished:", report.finished, "| ticks:", report.ticks, "| llm_calls:", report.llm_calls,
              "| rollbacks:", report.rollbacks, "| action_calls:", report.action_calls)
        print("response:", report.blackboard.get("response"))
    return report


if __name__ == "__main__":
    r = run(True)
    assert r.finished and r.blackboard["answer"] == "20%"
