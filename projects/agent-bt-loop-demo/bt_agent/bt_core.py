from __future__ import annotations

import copy
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional


class Status(Enum):
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    RUNNING = "RUNNING"


class Blackboard:
    def __init__(self, initial: Optional[Dict[str, Any]] = None) -> None:
        self._data: Dict[str, Any] = copy.deepcopy(initial or {})

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def snapshot(self) -> Dict[str, Any]:
        return copy.deepcopy(self._data)

    def restore(self, snap: Dict[str, Any]) -> None:
        self._data = copy.deepcopy(snap)

    def __contains__(self, key: str) -> bool:
        return key in self._data

    def __getitem__(self, key: str) -> Any:
        return self._data[key]

    def __setitem__(self, key: str, value: Any) -> None:
        self._data[key] = value

    def as_dict(self) -> Dict[str, Any]:
        return copy.deepcopy(self._data)


@dataclass
class TraceItem:
    tick: int
    node: str
    status: str
    detail: str = ""


@dataclass
class Context:
    tick: int
    bb: Blackboard
    trace: List[TraceItem] = field(default_factory=list)
    events: List[Dict[str, Any]] = field(default_factory=list)
    pending_replan: Optional[Dict[str, Any]] = None

    def log(self, node: str, status: Status, detail: str = "") -> None:
        self.trace.append(TraceItem(self.tick, node, status.value, detail))

    def event(self, kind: str, **data: Any) -> None:
        self.events.append({"tick": self.tick, "event": kind, **data})


class Node:
    name = "Node"

    def tick(self, ctx: Context) -> Status:
        status = self._tick(ctx)
        detail = getattr(self, "_detail", "")
        ctx.log(self.name, status, detail)
        return status

    def _tick(self, ctx: Context) -> Status:
        raise NotImplementedError

    def reset(self) -> None:
        return None


class Sequence(Node):
    """Try children left to right; remember the running child index across ticks."""

    def __init__(self, children: List[Node], name: str = "Sequence") -> None:
        self.children = children
        self.name = name
        self._idx = 0

    def _tick(self, ctx: Context) -> Status:
        while self._idx < len(self.children):
            child = self.children[self._idx]
            status = child.tick(ctx)
            if status == Status.RUNNING:
                self._detail = f"child {child.name}"
                return Status.RUNNING
            if status == Status.FAILURE:
                self._detail = f"{child.name} failed"
                self._idx = 0
                return Status.FAILURE
            self._idx += 1
        self._idx = 0
        self._detail = "all children succeeded"
        return Status.SUCCESS

    def reset(self) -> None:
        self._idx = 0
        for c in self.children:
            c.reset()


class Selector(Node):
    """Priority selector: re-evaluated from child 0 every tick (allows preemption)."""

    def __init__(self, children: List[Node], name: str = "Selector") -> None:
        self.children = children
        self.name = name

    def _tick(self, ctx: Context) -> Status:
        for child in self.children:
            status = child.tick(ctx)
            if status == Status.RUNNING:
                self._detail = f"child {child.name}"
                return Status.RUNNING
            if status == Status.SUCCESS:
                self._detail = f"{child.name} succeeded"
                return Status.SUCCESS
        self._detail = "all children failed"
        return Status.FAILURE

    def reset(self) -> None:
        for c in self.children:
            c.reset()


class Inverter(Node):
    def __init__(self, child: Node, name: str = "Inverter") -> None:
        self.child = child
        self.name = name

    def _tick(self, ctx: Context) -> Status:
        status = self.child.tick(ctx)
        if status == Status.SUCCESS:
            return Status.FAILURE
        if status == Status.FAILURE:
            return Status.SUCCESS
        return Status.RUNNING


class RepeatForever(Node):
    def __init__(self, child: Node, name: str = "RepeatForever") -> None:
        self.child = child
        self.name = name

    def _tick(self, ctx: Context) -> Status:
        self.child.tick(ctx)
        return Status.RUNNING


class Retry(Node):
    """Immediate bounded retry on FAILURE; RUNNING passes through untouched."""

    def __init__(self, child: Node, max_attempts: int = 3, name: str = "Retry") -> None:
        self.child = child
        self.max_attempts = max(1, int(max_attempts))
        self.name = name
        self._attempts = 0

    def _tick(self, ctx: Context) -> Status:
        while self._attempts < self.max_attempts:
            self._attempts += 1
            status = self.child.tick(ctx)
            if status == Status.SUCCESS:
                self._detail = f"succeeded on attempt {self._attempts}"
                self._attempts = 0
                return Status.SUCCESS
            if status == Status.RUNNING:
                return Status.RUNNING
            ctx.event("retry_failed_attempt", node=self.name, attempt=self._attempts)
        ctx.event("retry_exhausted", node=self.name, attempts=self._attempts)
        self._attempts = 0
        self._detail = "attempts exhausted"
        return Status.FAILURE

    def reset(self) -> None:
        self._attempts = 0
        self.child.reset()


class Condition(Node):
    def __init__(self, name: str, fn: Callable[[Context], bool]) -> None:
        self.name = name
        self.fn = fn

    def _tick(self, ctx: Context) -> Status:
        ok = bool(self.fn(ctx))
        return Status.SUCCESS if ok else Status.FAILURE


class Action(Node):
    def __init__(self, name: str, fn: Callable[[Context], Status]) -> None:
        self.name = name
        self.fn = fn

    def _tick(self, ctx: Context) -> Status:
        return self.fn(ctx)


@dataclass
class TickResult:
    status: Status
    tick: int
    trace: List[TraceItem]
    events: List[Dict[str, Any]]
    pending_replan: Optional[Dict[str, Any]]


class Runtime:
    """Tick-driven tree runtime with snapshot rollback and hot-swap support."""

    def __init__(self, root: Node, bb: Optional[Blackboard] = None,
                 initial_state: Optional[Dict[str, Any]] = None) -> None:
        self.root = root
        self.bb = bb if bb is not None else Blackboard(initial_state)
        self.tick_count = 0
        self.last_known_good = root
        self.replans = 0
        self.rollbacks = 0
        self.trace_log: List[TraceItem] = []
        self.events: List[Dict[str, Any]] = []

    def tick(self) -> TickResult:
        self.tick_count += 1
        snap = self.bb.snapshot()
        ctx = Context(tick=self.tick_count, bb=self.bb)
        try:
            status = self.root.tick(ctx)
        except Exception as exc:
            self.bb.restore(snap)
            old_root = self.root
            self.root = self.last_known_good
            self.root.reset()
            old_root.reset()
            self.rollbacks += 1
            ctx.event(
                "tick_exception",
                error=f"{type(exc).__name__}: {exc}",
                rolled_back=True,
                blackboard_restored=True,
                root_changed=(old_root is not self.root),
            )
            ctx.log("Runtime", Status.FAILURE, "exception rolled back")
            status = Status.FAILURE
        self.trace_log.extend(ctx.trace)
        self.events.extend(ctx.events)
        return TickResult(status, self.tick_count, ctx.trace, ctx.events, ctx.pending_replan)

    def hot_swap(self, new_root: Node) -> None:
        self.last_known_good = self.root
        self.root = new_root
        self.replans += 1

    def rollback(self) -> bool:
        if self.last_known_good is self.root:
            return False
        self.root = self.last_known_good
        self.rollbacks += 1
        return True
