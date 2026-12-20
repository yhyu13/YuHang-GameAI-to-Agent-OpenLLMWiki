from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from .bt_core import (
    Action,
    Blackboard,
    Condition,
    Context,
    Inverter,
    Node,
    Retry,
    Runtime,
    Selector,
    Sequence,
    Status,
    TickResult,
    TraceItem,
)

ActionFn = Callable[[Context], Status]
ConditionFn = Callable[[Context], bool]


class BuildError(ValueError):
    pass


def compile_tree(
    spec: Dict[str, Any],
    actions: Dict[str, ActionFn],
    conditions: Dict[str, ConditionFn],
    max_nodes: int = 60,
    max_depth: int = 10,
) -> Node:
    """Compile an LLM-emitted plan JSON into a real behavior tree, with validation."""
    counter = {"nodes": 0}

    def build(node_spec: Any, depth: int) -> Node:
        if not isinstance(node_spec, dict):
            raise BuildError("node spec must be an object")
        if depth > max_depth:
            raise BuildError(f"tree too deep (> {max_depth})")
        counter["nodes"] += 1
        if counter["nodes"] > max_nodes:
            raise BuildError(f"tree has too many nodes (> {max_nodes})")
        kind = node_spec.get("type")
        name = str(node_spec.get("name") or kind or "node")
        if kind in ("sequence", "selector"):
            children_spec = node_spec.get("children")
            if not isinstance(children_spec, list) or not children_spec:
                raise BuildError(f"{kind} requires non-empty children")
            children = [build(c, depth + 1) for c in children_spec]
            return Sequence(children, name) if kind == "sequence" else Selector(children, name)
        if kind == "inverter":
            return Inverter(build(node_spec.get("child"), depth + 1), name)
        if kind == "retry":
            return Retry(
                build(node_spec.get("child"), depth + 1),
                max_attempts=int(node_spec.get("max_attempts", 3)),
                name=name,
            )
        if kind == "condition":
            fn = conditions.get(name)
            if fn is None:
                raise BuildError(f"unknown condition: {name}")
            return Condition(name, fn)
        if kind == "action":
            fn = actions.get(name)
            if fn is None:
                raise BuildError(f"unknown action: {name}")
            return Action(name, fn)
        raise BuildError(f"unknown node type: {kind}")

    return build(spec, 1)


@dataclass
class RunReport:
    goal: str
    ticks: int
    finished: bool
    status: str
    llm_calls: int
    replans: int
    rollbacks: int
    action_calls: Dict[str, int]
    events: List[Dict[str, Any]]
    trace: List[TraceItem]
    blackboard: Dict[str, Any]
    lines: List[str] = field(default_factory=list)


class AgentLoop:
    """Real agent loop: every tick pulses the BT; LLM is called only on plan / replan."""

    def __init__(
        self,
        goal: str,
        planner: Any,
        actions: Dict[str, ActionFn],
        conditions: Dict[str, ConditionFn],
        initial_state: Optional[Dict[str, Any]] = None,
        max_ticks: int = 30,
        verbose: bool = True,
    ) -> None:
        self.goal = goal
        self.planner = planner
        self.actions = actions
        self.conditions = conditions
        self.max_ticks = max_ticks
        self.verbose = verbose
        self.lines: List[str] = []
        self.action_calls: Counter = Counter()
        self.llm_calls = 0
        self.bb = Blackboard(initial_state)
        self.bb.set("goal", goal)
        state = self.bb.snapshot()
        spec = planner.plan(goal, state, reason="initial")
        self.llm_calls += 1
        root = compile_tree(spec, self._wrapped_actions(), conditions)
        self.runtime = Runtime(root, self.bb)
        self.trace_events: List[Dict[str, Any]] = []

    def _wrapped_actions(self) -> Dict[str, ActionFn]:
        wrapped: Dict[str, ActionFn] = {}
        for name, fn in self.actions.items():
            def make(n: str, f: ActionFn) -> ActionFn:
                def run(ctx: Context) -> Status:
                    self.action_calls[n] += 1
                    return f(ctx)
                return run
            wrapped[name] = make(name, fn)
        return wrapped

    def _say(self, text: str) -> None:
        self.lines.append(text)
        if self.verbose:
            print(text)

    def replan(self, reason: str, tick: Optional[int] = None) -> bool:
        """Public hot-swap entry: ask the planner for a new plan and swap it in."""
        return self._apply_pending_replan({"reason": reason}, int(tick if tick is not None else self.runtime.tick_count))

    def _apply_pending_replan(self, pending: Dict[str, Any], tick: int) -> bool:
        reason = str(pending.get("reason") or "replan")
        state = self.bb.snapshot()
        spec = self.planner.plan(self.goal, state, reason=reason)
        self.llm_calls += 1
        try:
            new_root = compile_tree(spec, self._wrapped_actions(), self.conditions)
        except BuildError as exc:
            ev = {"tick": tick, "event": "replan_rejected", "reason": reason, "error": str(exc)}
            self.runtime.events.append(ev)
            self.trace_events.append(ev)
            self._say(f"  [tick {tick}] replan REJECTED: {exc} (kept old tree)")
            return False
        self.runtime.hot_swap(new_root)
        self.bb.set("plan_version", int(self.bb.get("plan_version", 1)) + 1)
        ev = {"tick": tick, "event": "replan_applied", "reason": reason, "version": self.bb.get("plan_version")}
        self.runtime.events.append(ev)
        self.trace_events.append(ev)
        self._say(f"  [tick {tick}] HOT-SWAP plan v{self.bb.get('plan_version')} (reason: {reason})")
        return True

    def run(self) -> RunReport:
        status = Status.RUNNING
        last_tick: Optional[TickResult] = None
        while self.runtime.tick_count < self.max_ticks:
            res = self.runtime.tick()
            last_tick = res
            status = res.status
            self.trace_events.extend(res.events)
            for ev in res.events:
                self._say(f"  [tick {res.tick}] event: {ev['event']} { {k: v for k, v in ev.items() if k not in ('tick', 'event')} }")
            if res.pending_replan:
                self._apply_pending_replan(res.pending_replan, res.tick)
                continue
            if self.bb.get("finished"):
                break
        finished = bool(self.bb.get("finished"))
        return RunReport(
            goal=self.goal,
            ticks=self.runtime.tick_count,
            finished=finished,
            status=status.value,
            llm_calls=self.llm_calls,
            replans=self.runtime.replans,
            rollbacks=self.runtime.rollbacks,
            action_calls=dict(self.action_calls),
            events=self.trace_events,
            trace=list(self.runtime.trace_log),
            blackboard=self.bb.snapshot(),
            lines=list(self.lines),
        )


def tree_spec_validate(spec: Dict[str, Any]) -> List[str]:
    """Static validation used by the planner before returning a plan."""
    errors: List[str] = []
    allowed = {"sequence", "selector", "inverter", "retry", "condition", "action"}
    count = {"n": 0}

    def walk(node: Any, depth: int) -> None:
        if not isinstance(node, dict):
            errors.append("node must be object")
            return
        count["n"] += 1
        if depth > 10:
            errors.append("depth > 10")
            return
        kind = node.get("type")
        if kind not in allowed:
            errors.append(f"unknown type {kind}")
            return
        if kind in ("sequence", "selector"):
            ch = node.get("children")
            if not isinstance(ch, list) or not ch:
                errors.append(f"{kind} needs children")
            else:
                for c in ch:
                    walk(c, depth + 1)
        elif kind == "inverter":
            walk(node.get("child"), depth + 1)
        elif kind == "retry":
            walk(node.get("child"), depth + 1)
        elif kind in ("condition", "action"):
            if not node.get("name"):
                errors.append(f"{kind} needs name")

    walk(spec, 1)
    if count["n"] > 60:
        errors.append("too many nodes")
    return errors
