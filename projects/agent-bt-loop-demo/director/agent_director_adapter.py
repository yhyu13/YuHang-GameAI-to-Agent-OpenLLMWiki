# -*- coding: utf-8 -*-
"""Director adapter over the real bt_agent.AgentLoop/BehaviorTree runtime.

The Director is a deterministic meta-controller: it observes per-tick
telemetry, emits directives, and the adapter applies only whitelisted
directives (context compression, reflection note, replan request, or stop).
It never mutates the tree directly.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bt_agent.agent import AgentLoop
from bt_agent.bt_core import Status
from director.director_demo import Director, DirectorConfig


@dataclass
class DirectedRunResult:
    finished: bool
    stopped_by: Optional[str]
    ticks: int
    llm_calls: int
    plan_version: int
    directives: List[Dict[str, Any]] = field(default_factory=list)
    director_events: List[Dict[str, Any]] = field(default_factory=list)
    final_level: int = 0
    tokens_used: float = 0.0
    tokens_limit: float = 0.0
    escalation: Optional[Dict[str, Any]] = None


class DirectedAgentLoop:
    """Wrap AgentLoop with a Director observing each tick of the real BT runtime."""

    def __init__(
        self,
        goal: str,
        planner: Any,
        actions: Dict[str, Any],
        conditions: Optional[Dict[str, Any]] = None,
        initial_state: Optional[Dict[str, Any]] = None,
        max_ticks: int = 20,
        token_limit: float = 4000.0,
        director_config: Optional[DirectorConfig] = None,
        run_id: str = "directed-agent",
    ) -> None:
        self.loop = AgentLoop(
            goal=goal,
            planner=planner,
            actions=actions,
            conditions=conditions or {},
            initial_state=initial_state,
            max_ticks=max_ticks,
            verbose=False,
        )
        self.max_ticks = max_ticks
        self.token_limit = float(token_limit)
        self.tokens_used = 0.0
        self.director = Director(run_id=run_id, cfg=director_config)
        self.directives: List[Dict[str, Any]] = []
        self.escalation: Optional[Dict[str, Any]] = None
        self.stopped_by: Optional[str] = None
        self._prev_action_calls = 0
        self._prev_llm_calls = self.loop.llm_calls

    def _action_delta(self) -> int:
        total = sum(self.loop.action_calls.values())
        delta = total - self._prev_action_calls
        self._prev_action_calls = total
        return max(0, delta)

    def _observe(self, res: Any) -> Dict[str, Any]:
        tick = res.tick
        actions = self._action_delta()
        llm_delta = max(0, self.loop.llm_calls - self._prev_llm_calls)
        self._prev_llm_calls = self.loop.llm_calls
        tokens_delta = 300.0 * llm_delta + 60.0 * max(1, actions)
        self.tokens_used += tokens_delta
        exceptions = [e for e in res.events if e.get("event") == "tick_exception"]
        retry_exhausted = [e for e in res.events if e.get("event") == "retry_exhausted"]
        failed = res.status == Status.FAILURE or bool(exceptions) or bool(retry_exhausted)
        signature = None
        if exceptions:
            signature = "exception:" + str(exceptions[0].get("error", "unknown"))[:80]
        elif retry_exhausted:
            signature = "retry_exhausted:" + str(retry_exhausted[0].get("node", "node"))
        bb_size = len(self.loop.bb.as_dict())
        context_fill = min(0.98, 0.18 + 0.06 * bb_size + 0.02 * tick)
        failure_events = exceptions or retry_exhausted or [e for e in res.events if e.get("event") == "tool_failed"]
        progress = bool(self.loop.bb.get("finished")) or ((res.status == Status.SUCCESS or res.pending_replan is not None) and not failure_events)
        return {
            "tick": tick,
            "phase": "done" if self.loop.bb.get("finished") else "running",
            "attempts": max(1, actions),
            "failures": 1 if failed else 0,
            "progress": progress,
            "tokens_delta": tokens_delta,
            "tokens_used": self.tokens_used,
            "token_limit": self.token_limit,
            "max_ticks": self.max_ticks,
            "latency_ms": 0.0,
            "context_fill": context_fill,
            "error_signature": signature,
        }

    def _apply(self, directive: Dict[str, Any], tick: int) -> Dict[str, Any]:
        action = directive.get("action")
        effect: Dict[str, Any] = {"applied_by": "adapter"}
        if action == "compress_context":
            trimmed = 0
            for key in list(self.loop.bb.as_dict().keys()):
                val = self.loop.bb.get(key)
                if isinstance(val, list) and len(val) > 4:
                    trimmed += len(val) - 4
                    self.loop.bb.set(key, val[-4:])
            effect["trimmed_items"] = trimmed
        elif action == "reflect":
            notes = list(self.loop.bb.get("_director_reflections") or [])
            notes.append(f"tick {tick}: reflect requested")
            self.loop.bb.set("_director_reflections", notes[-4:])
            effect["reflections"] = len(notes)
        elif action == "switch_strategy":
            ok = self.loop.replan("director:switch_strategy", tick)
            effect["replanned"] = bool(ok)
            effect["plan_version"] = self.loop.bb.get("plan_version")
        elif action == "degrade_resources":
            self.loop.bb.set("_director_degraded", True)
        elif action == "restore_resources":
            self.loop.bb.set("_director_degraded", False)
        elif action in ("pause_escalate", "abort"):
            self.stopped_by = action
            self.escalation = directive.get("escalation")
            effect["stopped"] = True
        return effect

    def run(self) -> DirectedRunResult:
        while self.loop.runtime.tick_count < self.max_ticks:
            res = self.loop.runtime.tick()
            obs = self._observe(res)
            directives = self.director.on_tick(obs)
            for d in directives:
                effect = self._apply(d, res.tick)
                self.director.ack(d, res.tick, "adapter", effect)
                self.directives.append(d)
            if self.stopped_by:
                break
            if res.pending_replan:
                self.loop._apply_pending_replan(res.pending_replan, res.tick)
                continue
            if self.loop.bb.get("finished"):
                break
        final = self.director.finalize(self.loop.runtime.tick_count, self.stopped_by or ("finished" if self.loop.bb.get("finished") else "max_ticks"))
        self.director_events = list(self.director.events)
        return DirectedRunResult(
            finished=bool(self.loop.bb.get("finished")),
            stopped_by=self.stopped_by,
            ticks=self.loop.runtime.tick_count,
            llm_calls=self.loop.llm_calls,
            plan_version=int(self.loop.bb.get("plan_version", 1)),
            directives=list(self.directives),
            director_events=self.director_events,
            final_level=self.director.level,
            tokens_used=self.tokens_used,
            tokens_limit=self.token_limit,
            escalation=self.escalation,
        )


class AlwaysFailPlanner:
    """Planner for the stubborn-blocker scenario: replan keeps producing failing trees."""

    def __init__(self) -> None:
        self.reasons: List[str] = []

    def plan(self, goal: str, state: dict, reason: str = "initial") -> dict:
        self.reasons.append(reason)
        return {
            "type": "selector",
            "name": "root",
            "children": [
                {
                    "type": "sequence",
                    "name": "try_and_replan",
                    "children": [
                        {
                            "type": "retry",
                            "name": "retry_fail",
                            "max_attempts": 1,
                            "child": {"type": "action", "name": "stubborn_fail"},
                        },
                        {"type": "action", "name": "request_replan"},
                    ],
                },
                {"type": "action", "name": "request_replan"},
            ],
        }


def build_stubborn_actions():
    def stubborn_fail(ctx) -> Status:
        ctx.event("tool_failed", tool="stubborn_fail")
        return Status.FAILURE

    def request_replan(ctx) -> Status:
        ctx.pending_replan = {"reason": "tool keeps failing"}
        return Status.SUCCESS

    return {"stubborn_fail": stubborn_fail, "request_replan": request_replan}


class HealthyPlanner:
    def plan(self, goal: str, state: dict, reason: str = "initial") -> dict:
        return {
            "type": "sequence",
            "name": "quick",
            "children": [{"type": "action", "name": "do_work"}, {"type": "action", "name": "finish"}],
        }


def build_healthy_actions():
    def do_work(ctx) -> Status:
        ctx.bb.set("progress", 100)
        return Status.SUCCESS

    def finish(ctx) -> Status:
        ctx.bb.set("finished", True)
        return Status.SUCCESS

    return {"do_work": do_work, "finish": finish}
