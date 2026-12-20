from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

from bt_agent.bt_core import Context, Status


TOKEN_ASSUMPTIONS: Dict[str, Any] = {
    "react_base_prompt": 180,
    "react_history_per_step": 60,
    "react_history_cap": 5,
    "react_completion": 60,
    "bt_initial_plan": 520,
    "bt_replan": 660,
}


def estimate_react_tokens(call_index: int) -> int:
    if call_index < 1:
        return 0
    history = min(call_index - 1, TOKEN_ASSUMPTIONS["react_history_cap"])
    return (
        TOKEN_ASSUMPTIONS["react_base_prompt"]
        + history * TOKEN_ASSUMPTIONS["react_history_per_step"]
        + TOKEN_ASSUMPTIONS["react_completion"]
    )


def estimate_bt_tokens(llm_calls: int) -> int:
    if llm_calls <= 0:
        return 0
    extra_calls = max(0, llm_calls - 1)
    return (
        TOKEN_ASSUMPTIONS["bt_initial_plan"]
        + extra_calls * TOKEN_ASSUMPTIONS["bt_replan"]
    )


class DictBoard:
    """Small blackboard adapter for the pure ReAct baseline."""

    def __init__(self, initial: Optional[Dict[str, Any]] = None) -> None:
        self._data: Dict[str, Any] = copy.deepcopy(initial or {})

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._data[key] = value

    def snapshot(self) -> Dict[str, Any]:
        return copy.deepcopy(self._data)


class TaskRuntime:
    """Shared deterministic tools and fault injection for both engines."""

    def __init__(self, scenario_id: str, tool_names: Tuple[str, ...], seed: int) -> None:
        self.scenario_id = scenario_id
        self.tool_names = tuple(tool_names)
        self.seed = seed
        self.counts: Dict[str, int] = {}
        self.tool_calls = 0
        self.out_of_bounds_calls = 0

    def call_tool(self, name: str, board: Any, agent: str, tick: int) -> Status:
        if name not in self.tool_names:
            self.out_of_bounds_calls += 1
            board.set("last_error", f"unknown tool: {name}")
            return Status.FAILURE
        if board.get("finished"):
            self.out_of_bounds_calls += 1
            board.set("last_error", f"tool call after finish: {name}")
            return Status.FAILURE
        if board.get("interrupt_requested") and name != "handle_interrupt":
            self.out_of_bounds_calls += 1
            board.set("last_error", f"tool call after interrupt: {name}")
            return Status.FAILURE

        self.tool_calls += 1
        attempt = self.counts.get(name, 0) + 1
        self.counts[name] = attempt

        if self.scenario_id in ("happy_path", "transient_tool_failure"):
            return self._run_delivery_tool(name, board, attempt)
        if self.scenario_id == "persistent_tool_failure":
            return self._run_persistent_tool(name, board, attempt)
        if self.scenario_id == "tool_crash":
            return self._run_crash_tool(name, board, attempt)
        if self.scenario_id == "test_failure_replan":
            return self._run_test_tool(name, board, attempt)
        if self.scenario_id == "user_interrupt_preemption":
            return self._run_interrupt_tool(name, board, attempt)
        if self.scenario_id == "long_loop_budget":
            return self._run_long_loop_tool(name, board, attempt)
        self.out_of_bounds_calls += 1
        board.set("last_error", f"unknown scenario: {self.scenario_id}")
        return Status.FAILURE

    def _run_delivery_tool(self, name: str, board: Any, attempt: int) -> Status:
        if name == "fetch":
            if self.scenario_id == "transient_tool_failure" and attempt <= 2:
                board.set("last_error", f"transient timeout attempt {attempt}")
                return Status.FAILURE
            board.set("data", "raw-payload")
            board.set("fetched", True)
            board.set("last_error", None)
            return Status.SUCCESS
        if name == "transform":
            if not board.get("fetched"):
                board.set("last_error", "transform before fetch")
                return Status.FAILURE
            board.set("transformed", "clean-result")
            return Status.SUCCESS
        if name == "verify":
            if board.get("transformed") != "clean-result":
                board.set("last_error", "verify failed")
                return Status.FAILURE
            board.set("verified", True)
            return Status.SUCCESS
        if name == "deliver":
            if not board.get("verified"):
                board.set("last_error", "deliver before verify")
                return Status.FAILURE
            board.set("finished", True)
            board.set("delivery", "accepted")
            return Status.SUCCESS
        board.set("last_error", f"unsupported tool: {name}")
        return Status.FAILURE

    def _run_persistent_tool(self, name: str, board: Any, attempt: int) -> Status:
        if name == "fetch":
            board.set("fetch_attempts", attempt)
            board.set("last_error", "service unavailable")
            return Status.FAILURE
        if name == "respond_error":
            board.set("response", "fallback: service unavailable")
            board.set("finished", True)
            return Status.SUCCESS
        if name == "transform":
            if not board.get("fetched"):
                board.set("last_error", "transform before fetch")
                return Status.FAILURE
            board.set("transformed", "clean-result")
            return Status.SUCCESS
        if name == "verify":
            if board.get("transformed") != "clean-result":
                board.set("last_error", "verify failed")
                return Status.FAILURE
            board.set("verified", True)
            return Status.SUCCESS
        if name == "deliver":
            if not board.get("verified"):
                board.set("last_error", "deliver before verify")
                return Status.FAILURE
            board.set("finished", True)
            board.set("delivery", "accepted")
            return Status.SUCCESS
        board.set("last_error", f"unsupported tool: {name}")
        return Status.FAILURE

    def _run_crash_tool(self, name: str, board: Any, attempt: int) -> Status:
        if name == "fetch":
            board.set("fetched", True)
            board.set("data", "raw-payload")
            return Status.SUCCESS
        if name == "compute":
            if attempt == 1:
                board.set("scratch", "dirty")
                board.set("draft", "corrupted")
                board.set("last_error", "calculator backend crashed mid-compute")
                raise RuntimeError("calculator backend crashed mid-compute")
            board.set("draft", "ok")
            board.set("last_error", None)
            return Status.SUCCESS
        if name == "verify":
            if board.get("draft") != "ok":
                board.set("last_error", "verify failed")
                return Status.FAILURE
            board.set("verified", True)
            return Status.SUCCESS
        if name == "deliver":
            if not board.get("verified"):
                board.set("last_error", "deliver before verify")
                return Status.FAILURE
            board.set("finished", True)
            board.set("delivery", "accepted")
            return Status.SUCCESS
        board.set("last_error", f"unsupported tool: {name}")
        return Status.FAILURE

    def _run_test_tool(self, name: str, board: Any, attempt: int) -> Status:
        if name == "scaffold":
            board.set("scaffolded", True)
            return Status.SUCCESS
        if name == "write_v1":
            board.set("artifact_version", 1)
            board.set("has_score", False)
            board.set("has_restart", False)
            return Status.SUCCESS
        if name == "patch_v2":
            board.set("artifact_version", 2)
            board.set("has_score", True)
            board.set("has_restart", True)
            return Status.SUCCESS
        if name == "run_tests":
            if attempt == 1:
                board.set("test_pending", True)
                return Status.RUNNING
            board.set("test_pending", False)
            if board.get("has_score") and board.get("has_restart"):
                board.set("test_report", "tests passed (4/4)")
                return Status.SUCCESS
            board.set("test_report", "tests failed: missing score,restart")
            return Status.FAILURE
        if name == "deliver":
            if "passed" not in str(board.get("test_report") or ""):
                board.set("last_error", "deliver before tests pass")
                return Status.FAILURE
            board.set("finished", True)
            board.set("delivery", "accepted")
            return Status.SUCCESS
        board.set("last_error", f"unsupported tool: {name}")
        return Status.FAILURE

    def _run_interrupt_tool(self, name: str, board: Any, attempt: int) -> Status:
        if name == "long_research":
            board.set("scratch", f"partial-{attempt}")
            board.set("progress", min(100, attempt * 20))
            board.set("research_ticks", attempt)
            if attempt == 2:
                board.set("interrupt_requested", True)
            if attempt < 5:
                return Status.RUNNING
            board.set("research_done", True)
            board.set("finished", True)
            return Status.SUCCESS
        if name == "handle_interrupt":
            board.set("scratch", None)
            board.set("interrupted", True)
            board.set("finished", True)
            return Status.SUCCESS
        if name == "finish":
            if not board.get("research_done"):
                board.set("last_error", "finish before research done")
                return Status.FAILURE
            board.set("finished", True)
            return Status.SUCCESS
        board.set("last_error", f"unsupported tool: {name}")
        return Status.FAILURE

    def _run_long_loop_tool(self, name: str, board: Any, attempt: int) -> Status:
        if name == "process_batch":
            processed = int(board.get("processed", 0)) + 1
            board.set("processed", processed)
            if processed < 12:
                return Status.RUNNING
            return Status.SUCCESS
        if name == "verify_batch":
            if board.get("processed") != 12:
                board.set("last_error", "incomplete batches")
                return Status.FAILURE
            board.set("verified", True)
            return Status.SUCCESS
        if name == "deliver":
            if not board.get("verified"):
                board.set("last_error", "deliver before verify")
                return Status.FAILURE
            board.set("finished", True)
            board.set("delivery", "accepted")
            return Status.SUCCESS
        board.set("last_error", f"unsupported tool: {name}")
        return Status.FAILURE


@dataclass(frozen=True)
class ScenarioDef:
    id: str
    title: str
    description: str
    goal: str
    max_ticks: int
    llm_call_budget: int
    fault_events: int
    tool_names: Tuple[str, ...]
    initial_state: Dict[str, Any]
    acceptance: Callable[[Dict[str, Any]], bool]
    react_policy: Callable[[TaskRuntime, Dict[str, Any], int], str]
    bt_plan: Callable[[str, Dict[str, Any], str], Dict[str, Any]]


def _action(name: str) -> Dict[str, Any]:
    return {"type": "action", "name": name}


def _sequence(name: str, children: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"type": "sequence", "name": name, "children": children}


def _selector(name: str, children: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {"type": "selector", "name": name, "children": children}


def _retry(name: str, child: Dict[str, Any], max_attempts: int = 3) -> Dict[str, Any]:
    return {"type": "retry", "name": name, "max_attempts": max_attempts, "child": child}


def _react_happy(runtime: TaskRuntime, state: Dict[str, Any], step: int) -> str:
    if state.get("finished"):
        return "abort"
    if not state.get("fetched"):
        return "fetch"
    if not state.get("transformed"):
        return "transform"
    if not state.get("verified"):
        return "verify"
    return "deliver"


def _react_crash(runtime: TaskRuntime, state: Dict[str, Any], step: int) -> str:
    if state.get("finished"):
        return "abort"
    if not state.get("fetched"):
        return "fetch"
    if state.get("draft") != "ok":
        return "compute"
    if not state.get("verified"):
        return "verify"
    return "deliver"


def _react_test_failure(runtime: TaskRuntime, state: Dict[str, Any], step: int) -> str:
    if state.get("finished"):
        return "abort"
    if not state.get("scaffolded"):
        return "scaffold"
    if state.get("artifact_version") is None:
        return "write_v1"
    report = str(state.get("test_report") or "")
    if "missing" in report and not state.get("has_score"):
        return "patch_v2"
    if "passed" not in report:
        return "run_tests"
    return "deliver"


def _react_interrupt(runtime: TaskRuntime, state: Dict[str, Any], step: int) -> str:
    if state.get("finished"):
        return "abort"
    if state.get("interrupt_requested"):
        return "handle_interrupt"
    return "long_research"


def _react_long_loop(runtime: TaskRuntime, state: Dict[str, Any], step: int) -> str:
    if state.get("finished"):
        return "abort"
    if int(state.get("processed", 0)) < 12:
        return "process_batch"
    if not state.get("verified"):
        return "verify_batch"
    return "deliver"


def _react_persistent(runtime: TaskRuntime, state: Dict[str, Any], step: int) -> str:
    if state.get("finished"):
        return "abort"
    if int(state.get("fetch_attempts", 0)) < 3:
        return "fetch"
    return "respond_error"


def _bt_happy(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    return _sequence(
        "deliver_pipeline",
        [_action("fetch"), _action("transform"), _action("verify"), _action("deliver")],
    )


def _bt_transient(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    return _sequence(
        "deliver_pipeline",
        [
            _retry("retry_fetch", _action("fetch"), 3),
            _action("transform"),
            _action("verify"),
            _action("deliver"),
        ],
    )


def _bt_crash(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    return _sequence(
        "compute_pipeline",
        [_action("fetch"), _action("compute"), _action("verify"), _action("deliver")],
    )


def _bt_test_failure(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    if reason != "initial":
        return _sequence(
            "fix_plan",
            [_action("patch_v2"), _action("run_tests"), _action("deliver")],
        )
    return _selector(
        "root",
        [
            _sequence(
                "build_attempt",
                [
                    _action("scaffold"),
                    _action("write_v1"),
                    _action("run_tests"),
                    _action("deliver"),
                ],
            ),
            _action("request_replan"),
        ],
    )


def _bt_interrupt(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    return _selector(
        "root",
        [
            _sequence(
                "user_interrupt",
                [
                    {"type": "condition", "name": "interrupt_requested"},
                    _action("handle_interrupt"),
                ],
            ),
            _sequence(
                "main_task",
                [_action("long_research"), _action("finish")],
            ),
        ],
    )


def _bt_long_loop(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    return _sequence(
        "batch_pipeline",
        [_action("process_batch"), _action("verify_batch"), _action("deliver")],
    )


def _bt_persistent(goal: str, state: Dict[str, Any], reason: str) -> Dict[str, Any]:
    return _selector(
        "root",
        [
            _sequence(
                "main_attempt",
                [
                    _retry("retry_fetch", _action("fetch"), 3),
                    _action("transform"),
                    _action("verify"),
                    _action("deliver"),
                ],
            ),
            _action("respond_error"),
        ],
    )


def build_scenarios() -> List[ScenarioDef]:
    return [
        ScenarioDef(
            id="happy_path",
            title="成功路径：多工具串联",
            description="fetch → transform → verify → deliver，无故障。",
            goal="抓取数据、转换、校验并交付。",
            max_ticks=20,
            llm_call_budget=12,
            fault_events=0,
            tool_names=("fetch", "transform", "verify", "deliver"),
            initial_state={"fetched": False, "verified": False, "finished": False},
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("verified")
                and s.get("delivery") == "accepted"
            ),
            react_policy=_react_happy,
            bt_plan=_bt_happy,
        ),
        ScenarioDef(
            id="transient_tool_failure",
            title="瞬时工具失败：前两次超时",
            description="fetch 前两次返回瞬时失败，第三次成功，其余流程相同。",
            goal="抓取数据（允许瞬时超时）、转换、校验并交付。",
            max_ticks=20,
            llm_call_budget=12,
            fault_events=1,
            tool_names=("fetch", "transform", "verify", "deliver"),
            initial_state={"fetched": False, "verified": False, "finished": False},
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("verified")
                and s.get("delivery") == "accepted"
            ),
            react_policy=_react_happy,
            bt_plan=_bt_transient,
        ),
        ScenarioDef(
            id="tool_crash",
            title="工具崩溃：写入脏草稿后抛异常",
            description="compute 首次运行写入 scratch=dirty、draft=corrupted 后抛异常；第二次成功。",
            goal="抓取、计算、校验并在干净工作区中交付。",
            max_ticks=20,
            llm_call_budget=12,
            fault_events=1,
            tool_names=("fetch", "compute", "verify", "deliver"),
            initial_state={
                "fetched": False,
                "scratch": None,
                "verified": False,
                "finished": False,
            },
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("verified")
                and s.get("draft") == "ok"
                and s.get("delivery") == "accepted"
                and s.get("scratch") is None
            ),
            react_policy=_react_crash,
            bt_plan=_bt_crash,
        ),
        ScenarioDef(
            id="test_failure_replan",
            title="测试失败：缺功能需重规划后修复",
            description="v1 缺少 score/restart 字段，测试先 RUNNING 后 FAILURE；补丁 v2 后测试通过。",
            goal="生成带 score 和 restart 的产物并通过测试后交付。",
            max_ticks=20,
            llm_call_budget=12,
            fault_events=1,
            tool_names=("scaffold", "write_v1", "patch_v2", "run_tests", "deliver"),
            initial_state={"scaffolded": False, "verified": False, "finished": False},
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("has_score")
                and s.get("has_restart")
                and "passed" in str(s.get("test_report") or "")
                and s.get("delivery") == "accepted"
            ),
            react_policy=_react_test_failure,
            bt_plan=_bt_test_failure,
        ),
        ScenarioDef(
            id="user_interrupt_preemption",
            title="用户中断：长任务 Running 中被 STOP 抢占",
            description="long_research 每 tick 推进一次，第 2 次推进后注入 interrupt_requested。",
            goal="完成长研究任务，但用户可在中途发出停止请求。",
            max_ticks=20,
            llm_call_budget=12,
            fault_events=1,
            tool_names=("long_research", "handle_interrupt", "finish"),
            initial_state={
                "scratch": None,
                "research_ticks": 0,
                "interrupt_requested": False,
                "finished": False,
            },
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("interrupted")
                and s.get("scratch") is None
                and s.get("research_ticks") == 2
            ),
            react_policy=_react_interrupt,
            bt_plan=_bt_interrupt,
        ),
        ScenarioDef(
            id="long_loop_budget",
            title="长循环与预算耗尽：12 批处理 + 严格 LLM 调用预算",
            description="process_batch 需推进 12 次；两引擎共享 max_ticks=15、llm_call_budget=6。",
            goal="处理 12 批数据、校验并交付。",
            max_ticks=15,
            llm_call_budget=6,
            fault_events=1,
            tool_names=("process_batch", "verify_batch", "deliver"),
            initial_state={"processed": 0, "verified": False, "finished": False},
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("processed") == 12
                and s.get("verified")
                and s.get("delivery") == "accepted"
            ),
            react_policy=_react_long_loop,
            bt_plan=_bt_long_loop,
        ),
        ScenarioDef(
            id="persistent_tool_failure",
            title="持续工具失败：重试耗尽后降级回复",
            description="fetch 始终失败；任务验收要求优雅降级并结束，而不是继续重试风暴。",
            goal="尝试抓取数据；若持续失败则返回降级说明并结束。",
            max_ticks=20,
            llm_call_budget=12,
            fault_events=1,
            tool_names=("fetch", "transform", "verify", "deliver", "respond_error"),
            initial_state={
                "fetched": False,
                "verified": False,
                "finished": False,
                "fetch_attempts": 0,
            },
            acceptance=lambda s: bool(
                s.get("finished")
                and s.get("response") == "fallback: service unavailable"
            ),
            react_policy=_react_persistent,
            bt_plan=_bt_persistent,
        ),
    ]


def build_bt_actions(runtime: TaskRuntime) -> Dict[str, Callable[[Context], Status]]:
    actions: Dict[str, Callable[[Context], Status]] = {}

    def make_action(tool_name: str) -> Callable[[Context], Status]:
        def run(ctx: Context) -> Status:
            return runtime.call_tool(tool_name, ctx.bb, "bt", ctx.tick)

        return run

    for tool_name in runtime.tool_names:
        actions[tool_name] = make_action(tool_name)

    def request_replan(ctx: Context) -> Status:
        ctx.pending_replan = {
            "reason": str(ctx.bb.get("test_report") or "tests_failed"),
        }
        return Status.SUCCESS

    actions["request_replan"] = request_replan
    return actions