from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bt_agent.agent import AgentLoop
from bt_agent.bt_core import Context, Status

OUT_DIR = Path(__file__).resolve().parent / "out"
ARTIFACT = OUT_DIR / "snake.html"

V1_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><title>贪吃蛇</title>
<style>body{background:#111;color:#eee;font-family:sans-serif;text-align:center}</style></head>
<body><h1>贪吃蛇 v1</h1><canvas id="game" width="320" height="320"></canvas>
<script>const c=document.getElementById('game').getContext('2d');c.fillStyle='#2a2';c.fillRect(40,40,20,20);</script>
</body></html>
"""

V2_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><title>贪吃蛇</title>
<style>body{background:#111;color:#eee;font-family:sans-serif;text-align:center}</style></head>
<body><h1>贪吃蛇</h1>
<div>得分：<span id="score">0</span></div>
<canvas id="game" width="320" height="320"></canvas>
<button id="restart">重新开始</button>
<script>
const size = 16, cells = 20;
const ctx = document.getElementById('game').getContext('2d');
const scoreEl = document.getElementById('score');
let snake, dir, food, score, timer;
function reset() {
  snake = [{x: 10, y: 10}]; dir = {x: 1, y: 0}; score = 0; scoreEl.textContent = '0';
  placeFood(); clearInterval(timer); timer = setInterval(step, 120); draw();
}
function placeFood() { food = {x: Math.floor(Math.random() * cells), y: Math.floor(Math.random() * cells)}; }
function step() {
  const head = {x: snake[0].x + dir.x, y: snake[0].y + dir.y};
  if (head.x < 0 || head.y < 0 || head.x >= cells || head.y >= cells) return reset();
  snake.unshift(head);
  if (head.x === food.x && head.y === food.y) { score++; scoreEl.textContent = String(score); placeFood(); }
  else snake.pop();
  draw();
}
function draw() {
  ctx.fillStyle = '#111'; ctx.fillRect(0, 0, 320, 320);
  ctx.fillStyle = '#7ee0a0'; snake.forEach(p => ctx.fillRect(p.x * size, p.y * size, size - 1, size - 1));
  ctx.fillStyle = '#ffbd66'; ctx.fillRect(food.x * size, food.y * size, size - 1, size - 1);
}
document.getElementById('restart').onclick = reset;
window.addEventListener('keydown', e => {
  const map = {ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0]};
  if (map[e.key]) { dir = {x: map[e.key][0], y: map[e.key][1]}; e.preventDefault(); }
});
reset();
</script>
</body></html>
"""


class GamePlanner:
    """LLM stand-in: called at plan time and on replan with the failure report."""

    def __init__(self) -> None:
        self.received_reasons: list = []

    def plan(self, goal: str, state: dict, reason: str = "initial") -> dict:
        self.received_reasons.append(reason)
        if reason == "initial":
            return {
                "type": "selector",
                "name": "root",
                "children": [
                    {
                        "type": "sequence",
                        "name": "build_ship",
                        "children": [
                            {"type": "action", "name": "scaffold"},
                            {
                                "type": "retry",
                                "name": "retry_write",
                                "max_attempts": 2,
                                "child": {"type": "action", "name": "write_game"},
                            },
                            {"type": "action", "name": "run_tests"},
                            {"type": "action", "name": "finish"},
                        ],
                    },
                    {"type": "action", "name": "request_replan"},
                ],
            }
        report = str(state.get("test_report") or "unknown")
        if "missing" in report:
            return {
                "type": "sequence",
                "name": "fix_plan",
                "children": [
                    {
                        "type": "retry",
                        "name": "retry_patch",
                        "max_attempts": 2,
                        "child": {"type": "action", "name": "patch_game"},
                    },
                    {"type": "action", "name": "run_tests"},
                    {"type": "action", "name": "finish"},
                ],
            }
        return {
            "type": "sequence",
            "name": "give_up",
            "children": [{"type": "action", "name": "request_replan"}],
        }


def build_actions():
    stats = {"write_calls": 0, "test_calls": 0, "test_pending": False}

    def scaffold(ctx: Context) -> Status:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        ctx.bb.set("artifact", str(ARTIFACT))
        ctx.event("tool_ok", tool="scaffold")
        return Status.SUCCESS

    def write_game(ctx: Context) -> Status:
        stats["write_calls"] += 1
        if stats["write_calls"] == 1:
            ctx.event("tool_transient_error", tool="write_game", note="file lock busy")
            return Status.FAILURE
        ARTIFACT.write_text(V1_HTML, encoding="utf-8")
        ctx.event("tool_ok", tool="write_game", bytes=len(V1_HTML), version="v1")
        return Status.SUCCESS

    def patch_game(ctx: Context) -> Status:
        ARTIFACT.write_text(V2_HTML, encoding="utf-8")
        ctx.event("tool_ok", tool="patch_game", bytes=len(V2_HTML), version="v2")
        return Status.SUCCESS

    def run_tests(ctx: Context) -> Status:
        stats["test_calls"] += 1
        if not stats["test_pending"]:
            stats["test_pending"] = True
            ctx.event("tool_running", tool="run_tests", note="headless check started")
            return Status.RUNNING
        stats["test_pending"] = False
        if not ARTIFACT.exists():
            ctx.bb.set("test_report", "missing artifact file")
            return Status.FAILURE
        html = ARTIFACT.read_text(encoding="utf-8")
        missing = []
        if "<canvas" not in html:
            missing.append("canvas")
        if 'id="score"' not in html:
            missing.append("score display")
        if "restart" not in html.lower():
            missing.append("restart button")
        if missing:
            report = "missing: " + ", ".join(missing)
            ctx.bb.set("test_report", report)
            ctx.event("test_failed", report=report)
            return Status.FAILURE
        ctx.bb.set("test_report", "all checks passed")
        ctx.event("test_passed", checks=["canvas", "score display", "restart button"])
        return Status.SUCCESS

    def finish(ctx: Context) -> Status:
        ctx.bb.set("finished", True)
        ctx.bb.set("response", "已交付 single HTML 贪吃蛇：" + str(ARTIFACT))
        ctx.event("delivered", artifact=str(ARTIFACT))
        return Status.SUCCESS

    def request_replan(ctx: Context) -> Status:
        report = ctx.bb.get("test_report") or "unknown failure"
        ctx.pending_replan = {"reason": report}
        ctx.event("replan_requested", reason=report)
        return Status.SUCCESS

    actions = {
        "scaffold": scaffold,
        "write_game": write_game,
        "patch_game": patch_game,
        "run_tests": run_tests,
        "finish": finish,
        "request_replan": request_replan,
    }
    return actions, stats


def run(verbose: bool = True):
    planner = GamePlanner()
    actions, stats = build_actions()
    loop = AgentLoop(
        goal="用 single HTML 做一个贪吃蛇小游戏，要有分数显示和重新开始按钮",
        planner=planner,
        actions=actions,
        conditions={},
        initial_state={"project": "snake-game"},
        max_ticks=25,
        verbose=verbose,
    )
    report = loop.run()
    if verbose:
        print("== HtmlGame report ==")
        print("finished:", report.finished, "| ticks:", report.ticks, "| llm_calls:", report.llm_calls,
              "| replans:", report.replans, "| action_calls:", report.action_calls)
        print("planner reasons:", planner.received_reasons)
        print("artifact:", ARTIFACT, "exists:", ARTIFACT.exists())
    return report


if __name__ == "__main__":
    r = run(True)
    assert r.finished and r.replans == 1 and ARTIFACT.exists()
