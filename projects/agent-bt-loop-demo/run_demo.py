from __future__ import annotations

import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from demos import demo_math_tutor, demo_html_game, demo_interrupt_rollback


def esc(x) -> str:
    return html.escape(str(x))


def events_table(events) -> str:
    rows = []
    for ev in events:
        rest = {k: v for k, v in ev.items() if k not in ("tick", "event")}
        rows.append(
            "<tr><td>%s</td><td><code>%s</code></td><td>%s</td></tr>"
            % (esc(ev.get("tick", "")), esc(ev.get("event", "")), esc(rest))
        )
    return "<table><thead><tr><th>tick</th><th>event</th><th>data</th></tr></thead><tbody>%s</tbody></table>" % "".join(rows)


def build_html(math_rep, game_rep, interrupt_res, rollback_res) -> str:
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Behavior Tree Agent Loop · Trace Report</title>
<style>
:root{{--bg:#0a0f17;--panel:#101825;--line:#223044;--ink:#eef2f7;--sub:#9fb0c6;--dim:#64748b;--ok:#4ade80;--run:#fbbf24;--bad:#f87171;--accent:#38bdf8;--gold:#e8a33d}}
*{{box-sizing:border-box}} body{{margin:0;background:radial-gradient(1100px 600px at 15% -10%,#132238 0%,var(--bg) 55%);color:var(--ink);font-family:"Segoe UI","Microsoft YaHei",system-ui,sans-serif;line-height:1.55}}
.wrap{{max-width:1180px;margin:0 auto;padding:26px 16px 60px}}
h1{{font-size:24px;margin:0 0 6px}} h2{{font-size:16px;margin:0 0 8px;color:var(--sub);text-transform:uppercase;letter-spacing:.05em}}
p.lead{{color:var(--sub);font-size:13px;max-width:880px;margin:0 0 18px}}
.card{{background:linear-gradient(180deg,var(--panel),#0d1420);border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:16px}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:16px}}
.kpi{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:10px 12px}}
.kpi .v{{font-size:22px;font-weight:700}} .kpi .l{{font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.08em}}
table{{width:100%;border-collapse:collapse;font-size:12.5px;margin-top:6px}}
th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top;word-break:break-word}}
th{{color:var(--dim);font-size:11px;text-transform:uppercase;letter-spacing:.06em}}
code{{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;color:var(--accent)}}
.pill{{display:inline-block;font-size:11px;padding:1px 8px;border-radius:999px;border:1px solid currentColor}}
.ok{{color:var(--ok)}} .run{{color:var(--run)}} .bad{{color:var(--bad)}} .gold{{color:var(--gold)}}
pre{{background:#08101a;border:1px solid var(--line);border-radius:10px;padding:10px;overflow:auto;font-size:12px;color:#cfe3f7}}
ul{{margin:6px 0 0 18px;padding:0;font-size:13px;color:var(--sub)}}
@media(max-width:760px){{.grid{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body><div class="wrap">
<h1>Behavior Tree × Agent Loop · 最小骨架轨迹报告</h1>
<p class="lead">同一套可移植 BT 运行时（Status / Blackboard / Sequence / Selector / Retry / Hot-swap / Rollback），跑通三个真实 agent loop 场景：多工具 + 瞬时失败重试 + 异常回滚、测试失败后 LLM 重规划热替换、用户中断抢占与坏计划自动回滚。</p>
<div class="grid">
  <div class="kpi"><div class="v">{math_rep.ticks}</div><div class="l">Math ticks</div></div>
  <div class="kpi"><div class="v">{math_rep.llm_calls}</div><div class="l">Math LLM calls</div></div>
  <div class="kpi"><div class="v">{game_rep.replans}</div><div class="l">HTML game replans</div></div>
  <div class="kpi"><div class="v">{math_rep.rollbacks + rollback_res['rollbacks']}</div><div class="l">Rollbacks</div></div>
</div>

<div class="card"><h2>场景 A · 数学辅导个人 Agent（多工具 + 重试 + 异常回滚 + 异步 Running）</h2>
<p class="lead">目标：{esc(math_rep.goal)}；结果：{esc(math_rep.blackboard.get('response'))}</p>
<p><span class="pill ok">finished</span> ticks={math_rep.ticks} · llm_calls={math_rep.llm_calls} · rollbacks={math_rep.rollbacks} · actions={esc(math_rep.action_calls)}</p>
{events_table(math_rep.events)}</div>

<div class="card"><h2>场景 B · Single HTML 小游戏开发 Loop（工具失败重试 → 测试失败 → LLM 重规划热替换）</h2>
<p class="lead">目标：{esc(game_rep.goal)}；产出：{esc(game_rep.blackboard.get('artifact'))}</p>
<p><span class="pill ok">finished</span> ticks={game_rep.ticks} · llm_calls={game_rep.llm_calls} · replans={game_rep.replans} · actions={esc(game_rep.action_calls)}</p>
{events_table(game_rep.events)}</div>

<div class="card"><h2>场景 C1 · 用户中断抢占（高优先级分支打断 Running 任务）</h2>
<p><span class="pill ok">interrupted</span> ticks={interrupt_res['ticks']} · scratch={esc(interrupt_res['scratch'])}</p>
<pre>{esc(chr(10).join(interrupt_res['log']))}</pre></div>

<div class="card"><h2>场景 C2 · 坏计划热替换 → 异常自动回滚到 last_known_good + 黑板快照恢复</h2>
<p><span class="pill ok">recovered</span> rollbacks={rollback_res['rollbacks']} · rolled_back_ok={rollback_res['rolled_back_ok']}</p>
<pre>{esc(chr(10).join(rollback_res['log']))}</pre></div>
</div></body></html>"""


def main(verbose: bool = True) -> int:
    math_rep = demo_math_tutor.run(verbose=verbose)
    game_rep = demo_html_game.run(verbose=verbose)
    interrupt_res = demo_interrupt_rollback.demo_interrupt(verbose=verbose)
    rollback_res = demo_interrupt_rollback.demo_bad_hot_swap_rollback(verbose=verbose)
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    report = out / "trace-report.html"
    html_text = build_html(math_rep, game_rep, interrupt_res, rollback_res)
    root_variants = [str(ROOT), str(ROOT).replace(chr(92), chr(92) * 2), str(ROOT).replace(chr(92), '/')]
    for rv in sorted(root_variants, key=len, reverse=True):
        html_text = html_text.replace(rv, '.')
    report.write_text(html_text, encoding="utf-8")
    print("== ALL DEMOS DONE ==")
    print("trace report:", report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
