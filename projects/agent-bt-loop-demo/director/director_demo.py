#!/usr/bin/env python3
"""Agent Director minimal reference implementation + deterministic long-task simulation.

Maps Left 4 Dead AI Director / Needs & Schedules / Storylets onto an orchestrator's
pacing & budget governance layer for long-running agents.

Run:
    python director_demo.py
    python director_demo.py --replay-out replay-sample.jsonl

Zero third-party dependencies (Python 3.9+). Deterministic: no wall clock, no RNG.
Exit code 0 iff every built-in acceptance check passes.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCHEMA = "agent-director/v1"
POLICY_VERSION = "director-v1"
LEVEL_NAMES = {0: "CALM", 1: "CAUTION", 2: "PRESSURE", 3: "CRISIS", 4: "STOP"}
OUTCOME_DELAY_TICKS = 2
OUTCOME_DELAY_BY_ACTION = {"degrade_resources": 4}
ALLOWED_ACTIONS = {
    "compress_context",
    "degrade_resources",
    "restore_resources",
    "reflect",
    "switch_strategy",
    "pause_escalate",
    "abort",
}


@dataclass(frozen=True)
class DirectorConfig:
    # context hygiene
    context_enter: float = 0.80
    context_target: float = 0.42
    context_calm: float = 0.72
    compress_cooldown: int = 3
    # budget forecast
    forecast_enter: float = 1.00
    forecast_caution: float = 0.95
    forecast_exit: float = 0.85
    budget_hard_cap: float = 0.95
    signal_debounce: int = 2
    # latency
    latency_slo_ms: float = 1200.0
    latency_enter_ratio: float = 1.50
    latency_caution_ratio: float = 1.25
    latency_exit_ratio: float = 1.15
    # failures / stagnation
    fail_caution: float = 0.35
    fail_pressure: float = 0.55
    fail_exit: float = 0.30
    stagnation_crisis: int = 5
    # hysteresis / anti-thrash
    down_dwell: int = 2
    restore_dwell: int = 3
    reflect_cooldown: int = 3
    switch_cooldown: int = 4
    max_switches_per_signature: int = 1
    # EWMA weights and sliding window
    alpha_failure: float = 0.35
    alpha_burn: float = 0.40
    alpha_latency: float = 0.40
    retry_window: int = 8


class Director:
    """Deterministic, rule-based meta-controller. It never mutates the BT or tools directly."""

    def __init__(self, run_id: str, cfg: Optional[DirectorConfig] = None) -> None:
        self.run_id = run_id
        self.cfg = cfg or DirectorConfig()
        self.seq = 0
        self.events: List[Dict[str, Any]] = []
        self.level = 0
        self.calm_streak = 0
        self.dir_counter = 0
        # cooldown timestamps
        self.last_compress_tick = -999
        self.last_reflect_tick = -999
        self.last_switch_tick = -999
        self.last_degrade_tick = -999
        # EWMA / windows
        self.failure_temperature = 0.0
        self.burn_ewma: Optional[float] = None
        self.latency_ewma: Optional[float] = None
        self.retry_window: List[Tuple[int, int]] = []
        # streaks / episode state
        self.consecutive_failures = 0
        self.stagnation = 0
        self.current_signature: Optional[str] = None
        self.episode_failures = 0
        self.reflected_episode = False
        self.switches_for_signature: Dict[str, int] = {}
        self.post_switch_failures: Dict[str, int] = {}
        # latched signals
        self.budget_streak = 0
        self.latency_streak = 0
        self.budget_signal = False
        self.latency_signal = False
        self.degraded = False
        self.restore_streak = 0
        # audit / bookkeeping
        self.pending_outcomes: List[Dict[str, Any]] = []
        self._issue_metrics: Dict[str, Dict[str, Any]] = {}
        self.last_progress_tick = 0
        self.last_metrics: Dict[str, Any] = {}
        self._emit("policy", 0, {"policy_version": POLICY_VERSION, "thresholds": asdict(self.cfg)})

    # ---------- audit stream ----------
    def _emit(self, kind: str, tick: int, data: Dict[str, Any]) -> Dict[str, Any]:
        self.seq += 1
        ev = {"schema": SCHEMA, "run_id": self.run_id, "seq": self.seq, "tick": tick, "kind": kind, "data": data}
        self.events.append(ev)
        return ev

    def _emit_level(self, tick: int, before: int, after: int, rule_id: str) -> None:
        self._emit("level", tick, {
            "from": before, "to": after,
            "from_name": LEVEL_NAMES[before], "to_name": LEVEL_NAMES[after],
            "rule_id": rule_id,
        })

    # ---------- tick entry ----------
    def on_tick(self, obs: Dict[str, Any]) -> List[Dict[str, Any]]:
        tick = int(obs["tick"])
        metrics = self._update_metrics(obs)
        self.last_metrics = metrics

        self._update_level(tick, metrics)

        directive, held = self._select_directive(tick, obs, metrics)
        self._emit("observation", tick, {
            "phase": obs.get("phase"),
            "metrics": metrics,
            "level": self.level,
            "level_name": LEVEL_NAMES[self.level],
            "signals": {
                "budget_signal": self.budget_signal,
                "latency_signal": self.latency_signal,
                "degraded": self.degraded,
                "reflected_episode": self.reflected_episode,
                "restore_streak": self.restore_streak,
            },
            "held_rules": held,
        })

        self._evaluate_outcomes(tick, metrics)

        emitted: List[Dict[str, Any]] = []
        if directive is not None:
            if directive["action"] == "pause_escalate" and self.level < 4:
                before = self.level
                self.level = 4
                self._emit_level(tick, before, 4, directive["rule_id"])
            self._remember_cooldown(tick, directive["action"])
            self._issue_metrics[directive["directive_id"]] = copy.deepcopy(metrics)
            self._emit("directive", tick, directive)
            emitted.append(directive)
        return emitted

    def ack(self, directive: Dict[str, Any], tick: int, applied_by: str, effect: Dict[str, Any]) -> None:
        action = directive["action"]
        if action == "reflect":
            self.reflected_episode = True
        elif action == "degrade_resources":
            self.degraded = True
            self.restore_streak = 0
        elif action == "restore_resources":
            self.degraded = False
            self.restore_streak = 0
        elif action == "switch_strategy":
            sig = directive["params"]["avoid_signature"]
            self.switches_for_signature[sig] = self.switches_for_signature.get(sig, 0) + 1
        self._emit("applied", tick, {
            "directive_id": directive["directive_id"],
            "action": action,
            "applied_by": applied_by,
            "effect": effect,
        })
        if action != "pause_escalate":
            self.pending_outcomes.append({
                "directive_id": directive["directive_id"],
                "action": action,
                "rule_id": directive["rule_id"],
                "issued_tick": tick,
                "due_tick": tick + OUTCOME_DELAY_BY_ACTION.get(action, OUTCOME_DELAY_TICKS),
                "baseline": copy.deepcopy(self._issue_metrics.get(directive["directive_id"], self.last_metrics)),
            })

    def finalize(self, tick: int, status: str) -> Dict[str, Any]:
        counts = Counter(ev["data"]["action"] for ev in self.events if ev["kind"] == "directive")
        data = {
            "status": status,
            "ticks": tick,
            "level": self.level,
            "level_name": LEVEL_NAMES[self.level],
            "tokens_used": self.last_metrics.get("tokens_used", 0),
            "token_limit": self.last_metrics.get("token_limit", 0),
            "budget_used_ratio": self.last_metrics.get("budget_used_ratio", 0),
            "forecast_pressure": self.last_metrics.get("forecast_pressure", 0),
            "directive_counts": dict(sorted(counts.items())),
            "metrics_final": self.last_metrics,
        }
        self._emit("result", tick, data)
        return data

    # ---------- metrics ----------
    def _update_metrics(self, obs: Dict[str, Any]) -> Dict[str, Any]:
        cfg = self.cfg
        tick = int(obs["tick"])
        attempts = int(obs.get("attempts", 0))
        failures = int(obs.get("failures", 0))
        progress = bool(obs.get("progress"))
        tokens_delta = max(0.0, float(obs.get("tokens_delta", 0)))
        tokens_used = float(obs.get("tokens_used", 0))
        token_limit = max(1.0, float(obs.get("token_limit", 1)))
        max_ticks = int(obs.get("max_ticks", tick + 1))
        latency_ms = float(obs.get("latency_ms", 0))
        context_fill = float(obs.get("context_fill", 0))
        signature = obs.get("error_signature")

        sample = (failures / attempts) if attempts > 0 else 0.0
        if progress and failures == 0:
            sample = 0.0
        self.failure_temperature = cfg.alpha_failure * sample + (1 - cfg.alpha_failure) * self.failure_temperature

        self.burn_ewma = tokens_delta if self.burn_ewma is None else (
            cfg.alpha_burn * tokens_delta + (1 - cfg.alpha_burn) * self.burn_ewma)
        remaining_ticks = max(0, max_ticks - tick)
        projected_total = tokens_used + self.burn_ewma * remaining_ticks
        forecast_pressure = projected_total / token_limit
        budget_used_ratio = tokens_used / token_limit

        self.latency_ewma = latency_ms if self.latency_ewma is None else (
            cfg.alpha_latency * latency_ms + (1 - cfg.alpha_latency) * self.latency_ewma)
        latency_ratio = self.latency_ewma / cfg.latency_slo_ms

        self.retry_window.append((attempts, failures))
        if len(self.retry_window) > cfg.retry_window:
            self.retry_window.pop(0)
        win_attempts = sum(a for a, _ in self.retry_window)
        win_failures = sum(f for _, f in self.retry_window)
        retry_rate = (win_failures / win_attempts) if win_attempts else 0.0

        if progress:
            self.stagnation = 0
            self.consecutive_failures = 0
            self.last_progress_tick = tick
            self.reflected_episode = False
            self.current_signature = None
            self.episode_failures = 0
        else:
            self.stagnation += 1
        if failures > 0 and not progress:
            self.consecutive_failures += 1
            if signature is not None:
                if signature != self.current_signature:
                    self.current_signature = signature
                    self.episode_failures = 0
                    self.reflected_episode = False
                self.episode_failures += 1
                if self.switches_for_signature.get(signature, 0) > 0:
                    self.post_switch_failures[signature] = self.post_switch_failures.get(signature, 0) + 1

        # N-of-M debounce + latch with hysteresis
        self.budget_streak = self.budget_streak + 1 if forecast_pressure >= cfg.forecast_enter else 0
        if self.budget_streak >= cfg.signal_debounce:
            self.budget_signal = True
        if self.budget_signal and forecast_pressure <= cfg.forecast_exit:
            self.budget_signal = False
            self.budget_streak = 0

        self.latency_streak = self.latency_streak + 1 if latency_ratio >= cfg.latency_enter_ratio else 0
        if self.latency_streak >= cfg.signal_debounce:
            self.latency_signal = True
        if self.latency_signal and latency_ratio <= cfg.latency_exit_ratio:
            self.latency_signal = False
            self.latency_streak = 0

        if self.degraded and not self.budget_signal and not self.latency_signal:
            self.restore_streak += 1
        else:
            self.restore_streak = 0

        return {
            "tokens_used": round(tokens_used, 1),
            "token_limit": token_limit,
            "budget_used_ratio": round(budget_used_ratio, 3),
            "burn_rate_ewma": round(self.burn_ewma, 1),
            "forecast_pressure": round(forecast_pressure, 3),
            "context_fill": round(context_fill, 3),
            "latency_ewma_ms": round(self.latency_ewma, 1),
            "latency_ratio": round(latency_ratio, 3),
            "retry_rate": round(retry_rate, 3),
            "failure_temperature": round(self.failure_temperature, 3),
            "consecutive_failures": self.consecutive_failures,
            "stagnation_ticks": self.stagnation,
        }

    # ---------- level state machine ----------
    def _update_level(self, tick: int, m: Dict[str, Any]) -> None:
        cfg = self.cfg
        if self.level >= 4:
            return
        if self.consecutive_failures >= 6:
            target, why = 4, "level.max_consecutive_failures"
        elif (self.consecutive_failures >= 3 and self.reflected_episode) or (
                m["stagnation_ticks"] >= cfg.stagnation_crisis and m["failure_temperature"] >= cfg.fail_pressure):
            target, why = 3, "level.crisis_failure_or_stagnation"
        elif m["failure_temperature"] >= cfg.fail_pressure or self.budget_signal or self.latency_signal or (
                m["stagnation_ticks"] >= 4 and m["failure_temperature"] >= cfg.fail_caution):
            target, why = 2, "level.pressure"
        elif m["context_fill"] >= cfg.context_enter or m["failure_temperature"] >= cfg.fail_caution or (
                m["forecast_pressure"] >= cfg.forecast_caution) or m["latency_ratio"] >= cfg.latency_caution_ratio:
            target, why = 1, "level.caution"
        else:
            target, why = 0, "level.calm"

        if target > self.level:
            before = self.level
            self.level += 1
            self.calm_streak = 0
            self._emit_level(tick, before, self.level, why)
        elif target < self.level:
            calm = (
                m["context_fill"] < cfg.context_calm
                and m["failure_temperature"] < cfg.fail_exit
                and not self.budget_signal
                and not self.latency_signal
                and m["stagnation_ticks"] < 2
                and m["forecast_pressure"] < cfg.forecast_exit
                and m["latency_ratio"] < cfg.latency_exit_ratio
            )
            self.calm_streak = self.calm_streak + 1 if calm else 0
            if self.calm_streak >= cfg.down_dwell:
                before = self.level
                self.level -= 1
                self.calm_streak = 0
                self._emit_level(tick, before, self.level, "level.hysteresis_down")

    # ---------- rule table (one action per tick, priority ordered) ----------
    def _make(self, action: str, params: Dict[str, Any], rule_id: str, reason: str,
              evidence: Dict[str, Any], priority: int, ttl: int = 1,
              escalation: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        self.dir_counter += 1
        d: Dict[str, Any] = {
            "directive_id": f"d-{self.dir_counter:03d}",
            "action": action,
            "params": params,
            "rule_id": rule_id,
            "reason": reason,
            "evidence": evidence,
            "priority": priority,
            "ttl_ticks": ttl,
        }
        if escalation is not None:
            d["escalation"] = escalation
        return d

    def _select_directive(self, tick: int, obs: Dict[str, Any], m: Dict[str, Any]
                          ) -> Tuple[Optional[Dict[str, Any]], List[str]]:
        cfg = self.cfg
        held: List[str] = []

        # P100: escalation (hard stops cannot be overridden by any other rule)
        sig = self.current_signature
        if sig is not None and self.post_switch_failures.get(sig, 0) >= 2:
            packet = self._escalation_packet(tick, m, sig, "blocker_unresolved")
            return self._make(
                "pause_escalate", {"mode": "pause_and_ask", "reason_code": "blocker_unresolved"},
                "blocker.unresolved_after_switch",
                f"错误签名 {sig} 在切换策略后仍失败 {self.post_switch_failures[sig]} 次；判定外部阻塞，停止自动重试并升级用户。",
                {"signature": sig, "failures_after_switch": self.post_switch_failures[sig],
                 "switches_tried": self.switches_for_signature.get(sig, 0)},
                100, ttl=1, escalation=packet), held
        if m["budget_used_ratio"] >= cfg.budget_hard_cap:
            packet = self._escalation_packet(tick, m, sig or "budget", "budget_hard_cap")
            return self._make(
                "pause_escalate", {"mode": "pause_and_ask", "reason_code": "budget_hard_cap"},
                "budget.hard_cap",
                f"已用预算 {m['budget_used_ratio']:.0%} 达到硬上限 {cfg.budget_hard_cap:.0%}。",
                {"budget_used_ratio": m["budget_used_ratio"], "hard_cap": cfg.budget_hard_cap},
                100, ttl=1, escalation=packet), held
        if tick >= int(obs.get("max_ticks", tick + 1)):
            packet = self._escalation_packet(tick, m, "steps", "step_cap")
            return self._make(
                "pause_escalate", {"mode": "pause_and_ask", "reason_code": "step_cap"},
                "steps.hard_cap", f"达到最大步数 {obs.get('max_ticks')}。",
                {"tick": tick, "max_ticks": obs.get("max_ticks")}, 100, ttl=1, escalation=packet), held

        # P50: context compression
        if m["context_fill"] >= cfg.context_enter:
            if tick - self.last_compress_tick < cfg.compress_cooldown:
                held.append("compress_context:cooldown")
            elif self.level < 1:
                held.append("compress_context:level_not_caution")
            else:
                return self._make(
                    "compress_context",
                    {"target_fill": cfg.context_target, "keep_last_observations": 4,
                     "preserve_pinned_keys": ["goal", "plan_version", "acceptance", "open_questions"]},
                    "context.high_fill",
                    f"context_fill={m['context_fill']:.3f} 达到进入阈值 {cfg.context_enter:.2f}，压缩到 {cfg.context_target:.2f} 并保留 pinned facts。",
                    {"context_fill": m["context_fill"], "enter": cfg.context_enter, "target": cfg.context_target},
                    50), held

        # P60: reflection before strategy switch
        if self.level >= 2 and self.consecutive_failures >= 2:
            if self.reflected_episode:
                held.append("reflect:already_reflected_episode")
            elif tick - self.last_reflect_tick < cfg.reflect_cooldown:
                held.append("reflect:cooldown")
            else:
                return self._make(
                    "reflect",
                    {"scope": "last_failures", "output_to": "blackboard.reflection", "max_tokens": 400},
                    "failure.reflect_before_switch",
                    f"failure_temperature={m['failure_temperature']:.3f} 且连续失败 {self.consecutive_failures} 次；先花一次低成本反思定位原因，再决定是否换策略。",
                    {"failure_temperature": m["failure_temperature"], "consecutive_failures": self.consecutive_failures,
                     "signature": self.current_signature},
                    60), held

        # P70: strategy switch (replan)
        if self.level >= 3 and self.episode_failures >= 3 and self.current_signature:
            csig = self.current_signature
            if not self.reflected_episode:
                held.append("switch_strategy:requires_reflect_first")
            elif self.switches_for_signature.get(csig, 0) >= cfg.max_switches_per_signature:
                held.append("switch_strategy:signature_already_switched")
            elif tick - self.last_switch_tick < cfg.switch_cooldown:
                held.append("switch_strategy:cooldown")
            else:
                return self._make(
                    "switch_strategy",
                    {"reason": "repeated_failure", "avoid_signature": csig, "avoid_tool": csig.split(":")[-1],
                     "require": "new_approach_that_avoids_failed_tool_or_source"},
                    "failure.switch_strategy",
                    f"反思后同一签名 {csig} 仍失败 {self.episode_failures} 次；触发 replan，并要求新计划绕开该工具/来源。",
                    {"signature": csig, "episode_failures": self.episode_failures,
                     "switches_for_signature": self.switches_for_signature.get(csig, 0)},
                    70), held

        # P65: degrade resources (forecast overrun or latency SLO breach)
        if self.budget_signal or self.latency_signal:
            if self.degraded:
                held.append("degrade_resources:already_degraded")
            elif tick - self.last_degrade_tick < 3:
                held.append("degrade_resources:cooldown")
            else:
                causes = []
                if self.budget_signal:
                    causes.append("budget_forecast_overrun")
                if self.latency_signal:
                    causes.append("latency_slo_breach")
                return self._make(
                    "degrade_resources",
                    {"model_tier": "economy", "disable_tools": ["optional.web_search"], "max_tokens_per_tick": 1200},
                    "resource." + "_and_".join(causes),
                    f"触发降级：forecast_pressure={m['forecast_pressure']:.2f}，latency_ratio={m['latency_ratio']:.2f}；切到 economy 档并关闭可选慢工具，可随时由 restore_resources 恢复。",
                    {"cause": causes, "forecast_pressure": m["forecast_pressure"],
                     "latency_ratio": m["latency_ratio"], "forecast_enter": cfg.forecast_enter,
                     "latency_enter_ratio": cfg.latency_enter_ratio},
                    65), held

        # P40: restore resources after pressure cleared for restore_dwell checks
        if self.degraded and self.restore_streak >= cfg.restore_dwell:
            return self._make(
                "restore_resources",
                {"model_tier": "standard", "enable_tools": ["optional.web_search"]},
                "resource.pressure_cleared",
                f"预算预测与延迟连续 {self.restore_streak} 个检查低于退出阈值，恢复 standard 档。",
                {"forecast_pressure": m["forecast_pressure"], "forecast_exit": cfg.forecast_exit,
                 "latency_ratio": m["latency_ratio"], "latency_exit_ratio": cfg.latency_exit_ratio,
                 "restore_streak": self.restore_streak},
                40), held

        return None, held

    def _remember_cooldown(self, tick: int, action: str) -> None:
        if action == "compress_context":
            self.last_compress_tick = tick
        elif action == "reflect":
            self.last_reflect_tick = tick
        elif action == "switch_strategy":
            self.last_switch_tick = tick
        elif action == "degrade_resources":
            self.last_degrade_tick = tick

    # ---------- outcomes ----------
    def _evaluate_outcomes(self, tick: int, m: Dict[str, Any]) -> None:
        cfg = self.cfg
        still_pending: List[Dict[str, Any]] = []
        for p in self.pending_outcomes:
            if tick < p["due_tick"]:
                still_pending.append(p)
                continue
            action = p["action"]
            base = p["baseline"]
            verdict, ev = "inconclusive", {}
            if action == "compress_context":
                verdict = "effective" if m["context_fill"] < cfg.context_enter else "ineffective"
                ev = {"context_fill_now": m["context_fill"], "context_fill_at_issue": base["context_fill"],
                      "enter": cfg.context_enter}
            elif action == "degrade_resources":
                burn_cut = m["burn_rate_ewma"] <= 0.72 * max(1.0, base["burn_rate_ewma"])
                lat_cut = m["latency_ratio"] <= cfg.latency_exit_ratio
                verdict = "effective" if (burn_cut or lat_cut) else "ineffective"
                ev = {"burn_rate_at_issue": base["burn_rate_ewma"], "burn_rate_now": m["burn_rate_ewma"],
                      "latency_ratio_at_issue": base["latency_ratio"], "latency_ratio_now": m["latency_ratio"]}
            elif action == "restore_resources":
                ok = m["forecast_pressure"] < cfg.forecast_enter and m["latency_ratio"] < cfg.latency_enter_ratio
                verdict = "effective" if ok else "ineffective"
                ev = {"forecast_pressure_now": m["forecast_pressure"], "latency_ratio_now": m["latency_ratio"]}
            elif action == "reflect":
                switched = any(
                    e["kind"] == "directive" and e["data"].get("action") == "switch_strategy"
                    and p["issued_tick"] < e["tick"] <= tick
                    for e in self.events
                )
                verdict = "effective" if switched else "ineffective"
                ev = {"strategy_switch_within_window": switched, "window_ticks": tick - p["issued_tick"]}
            elif action == "switch_strategy":
                progressed = self.last_progress_tick > p["issued_tick"]
                verdict = "effective" if progressed else "ineffective"
                ev = {"progress_since_issue": progressed, "last_progress_tick": self.last_progress_tick,
                      "issued_tick": p["issued_tick"]}
            self._emit("outcome", tick, {
                "directive_id": p["directive_id"], "action": action, "rule_id": p["rule_id"],
                "issued_tick": p["issued_tick"], "due_tick": p["due_tick"],
                "verdict": verdict, "evidence": ev,
            })
        self.pending_outcomes = still_pending

    def _escalation_packet(self, tick: int, m: Dict[str, Any], sig: str, code: str) -> Dict[str, Any]:
        tried = []
        for ev in self.events:
            if ev["kind"] == "directive":
                d = ev["data"]
                tried.append({"tick": ev["tick"], "directive_id": d["directive_id"],
                              "action": d["action"], "rule_id": d["rule_id"]})
        return {
            "reason_code": code,
            "summary": "同一错误签名在切换策略后仍连续失败，判定为外部阻塞；停止自动重试并请用户决策。",
            "blocker": {
                "signature": sig,
                "failures_in_episode": self.episode_failures,
                "failures_after_switch": self.post_switch_failures.get(sig, 0),
                "switches_tried": self.switches_for_signature.get(sig, 0),
            },
            "spent": {
                "ticks": tick,
                "tokens_used": m["tokens_used"],
                "token_limit": m["token_limit"],
                "budget_used_ratio": m["budget_used_ratio"],
            },
            "tried": tried,
            "options": [
                {"id": "provide_access", "label": f"补充 {sig} 所需授权或凭据后继续"},
                {"id": "skip_subgoal", "label": "跳过该子目标并在交付中标注未验证"},
                {"id": "abort", "label": "终止任务并保留当前部分成果"},
            ],
            "preserve": {"blackboard_snapshot": f"bb-snap-{tick:03d}", "partial_results": True},
        }


class LongTaskSimulator:
    """Deterministic stand-in for an AgentLoop + BT runtime with a scripted task trajectory."""

    TOKEN_LIMIT = 90_000
    MAX_TICKS = 46
    RUN_ID = "run-demo-001"

    def __init__(self) -> None:
        self.tick = 0
        self.tokens_used = 0
        self.context_fill = 0.24
        self.degraded = False
        self.flaky_resolved = False

    def _script(self, tick: int) -> Dict[str, Any]:
        if tick <= 9:
            return {"phase": "normal", "attempts": 1, "failures": 0, "progress": True, "tokens": 900, "latency": 620, "sig": None, "ctx_inc": 0.065}
        if tick <= 16:
            return {"phase": "expensive_slow", "attempts": 1, "failures": 0, "progress": True, "tokens": 2600, "latency": 2600, "sig": None, "ctx_inc": 0.075}
        if tick <= 21:
            return {"phase": "normal", "attempts": 1, "failures": 0, "progress": True, "tokens": 950, "latency": 650, "sig": None, "ctx_inc": 0.065}
        if tick >= 28:
            return {"phase": "hard_blocker", "attempts": 2, "failures": 2, "progress": False, "tokens": 700, "latency": 800, "sig": "auth_required:api_x", "ctx_inc": 0.065}
        if not self.flaky_resolved:
            return {"phase": "flaky_source", "attempts": 2, "failures": 2, "progress": False, "tokens": 700, "latency": 800, "sig": "web_403:source_b", "ctx_inc": 0.065}
        return {"phase": "normal_after_replan", "attempts": 1, "failures": 0, "progress": True, "tokens": 950, "latency": 650, "sig": None, "ctx_inc": 0.065}

    def _apply(self, d: Dict[str, Any]) -> Dict[str, Any]:
        action = d["action"]
        if action == "compress_context":
            before = round(self.context_fill, 3)
            self.context_fill = float(d["params"]["target_fill"])
            return {"context_fill_before": before, "context_fill_after": self.context_fill,
                    "summarized_observations": 6, "pinned_preserved": d["params"]["preserve_pinned_keys"]}
        if action == "degrade_resources":
            self.degraded = True
            return {"model_tier": "economy", "disabled_tools": d["params"]["disable_tools"],
                    "burn_multiplier": 0.5, "latency_multiplier": 0.5}
        if action == "restore_resources":
            self.degraded = False
            return {"model_tier": "standard", "enabled_tools": d["params"]["enable_tools"]}
        if action == "reflect":
            return {"finding": "same error signature across attempts; retrying alone is unlikely to help; switch tool/source",
                    "written_to": "blackboard.reflection"}
        if action == "switch_strategy":
            sig = d["params"]["avoid_signature"]
            if sig == "web_403:source_b":
                self.flaky_resolved = True
                return {"plan_version": 2, "avoid": sig, "approach": "alternate_source", "hot_swap": True}
            return {"plan_version": 3, "avoid": sig, "approach": "local_cache_fallback", "hot_swap": True, "still_blocked": True}
        if action == "pause_escalate":
            return {"loop_paused": True, "escalation_packet_sent": True, "partial_results_preserved": True}
        return {}

    def run(self, director: Director) -> Dict[str, Any]:
        while self.tick < self.MAX_TICKS:
            self.tick += 1
            s = self._script(self.tick)
            mult = 0.5 if self.degraded else 1.0
            tokens = int(s["tokens"] * mult)
            latency = s["latency"] * mult
            self.tokens_used += tokens
            self.context_fill = min(0.99, self.context_fill + s["ctx_inc"])
            obs = {
                "tick": self.tick, "tokens_delta": tokens, "tokens_used": self.tokens_used,
                "token_limit": self.TOKEN_LIMIT, "max_ticks": self.MAX_TICKS,
                "context_fill": round(self.context_fill, 4), "latency_ms": latency,
                "attempts": s["attempts"], "failures": s["failures"], "progress": s["progress"],
                "error_signature": s["sig"], "phase": s["phase"],
            }
            directives = director.on_tick(obs)
            for d in directives:
                effect = self._apply(d)
                director.ack(d, self.tick, "sim-executor", effect)
                if d["action"] == "pause_escalate":
                    result = director.finalize(self.tick, "ESCALATED")
                    return {"status": "ESCALATED", "tick": self.tick, "events": director.events, "result": result}
        result = director.finalize(self.tick, "MAX_TICKS")
        return {"status": "MAX_TICKS", "tick": self.tick, "events": director.events, "result": result}


def run_simulation() -> Dict[str, Any]:
    director = Director(LongTaskSimulator.RUN_ID)
    sim = LongTaskSimulator()
    run = sim.run(director)
    run["directives"] = [ev for ev in run["events"] if ev["kind"] == "directive"]
    return run


# ---------- acceptance checks ----------
def run_checks(run: Dict[str, Any], events_for_replay: List[Dict[str, Any]]) -> List[Tuple[str, bool, str]]:
    events = run["events"]
    cfg = DirectorConfig()
    checks: List[Tuple[str, bool, str]] = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        checks.append((name, bool(ok), detail))

    directives = [ev for ev in events if ev["kind"] == "directive"]
    outcomes = [ev for ev in events if ev["kind"] == "outcome"]
    by_action: Dict[str, List[Dict[str, Any]]] = {}
    for ev in directives:
        by_action.setdefault(ev["data"]["action"], []).append(ev)

    # 1 schema + monotonic seq
    seqs = [ev.get("seq") for ev in events]
    ok_schema = all(
        set(["schema", "run_id", "seq", "tick", "kind", "data"]).issubset(ev.keys())
        and ev["schema"] == SCHEMA and ev["run_id"] == run["events"][0]["run_id"]
        for ev in events
    ) and seqs == list(range(1, len(events) + 1))
    add("schema_and_seq", ok_schema, f"{len(events)} events, seq 1..{len(events)}")

    # 2 at most one directive per tick
    ticks = [ev["tick"] for ev in directives]
    add("one_directive_per_tick", len(ticks) == len(set(ticks)), f"{len(directives)} directives on {len(set(ticks))} distinct ticks")

    # 3 explainability
    ok_explain = all(
        d["data"]["action"] in ALLOWED_ACTIONS
        and d["data"].get("rule_id") and d["data"].get("reason") and d["data"].get("evidence")
        and isinstance(d["data"].get("params"), dict)
        for d in directives
    )
    add("directives_explainable", ok_explain, f"{len(directives)} directives have rule_id/reason/evidence/params")

    # 4 context compression: triggers, threshold, cooldown
    comp = by_action.get("compress_context", [])
    comp_ticks = [ev["tick"] for ev in comp]
    comp_ok = (
        len(comp) >= 2
        and all(ev["data"]["evidence"]["context_fill"] >= cfg.context_enter for ev in comp)
        and all(b - a >= cfg.compress_cooldown for a, b in zip(comp_ticks, comp_ticks[1:]))
    )
    add("compress_triggers_and_cooldown", comp_ok, f"ticks={comp_ticks}")

    # 5 degrade / restore
    deg = by_action.get("degrade_resources", [])
    res = by_action.get("restore_resources", [])
    dr_ok = len(deg) == 1 and len(res) == 1 and res[0]["tick"] - deg[0]["tick"] >= cfg.restore_dwell + 1
    add("degrade_once_then_restore", dr_ok, f"degrade@{deg[0]['tick'] if deg else None}, restore@{res[0]['tick'] if res else None}")

    # 6 reflect precedes switch, and switches never repeat for the same signature
    refl = by_action.get("reflect", [])
    sw = by_action.get("switch_strategy", [])
    order_ok = bool(refl) and len(sw) >= 2 and refl[0]["tick"] < sw[0]["tick"]
    if order_ok:
        for s_ev in sw:
            prior = [r for r in refl if s_ev["tick"] - 3 <= r["tick"] < s_ev["tick"]]
            if not prior:
                order_ok = False
    sigs = [ev["data"]["params"]["avoid_signature"] for ev in sw]
    add("reflect_precedes_switch", order_ok, f"reflect ticks={[e['tick'] for e in refl]}, switch ticks={[e['tick'] for e in sw]}")
    add("no_repeat_switch_for_same_signature", len(sigs) == len(set(sigs)), f"signatures={sigs}")

    # 7 guard held (anti-thrash visibility)
    held_ticks = [ev["tick"] for ev in events if ev["kind"] == "observation" and ev["data"]["held_rules"]]
    held_no_dir = [t for t in held_ticks if t not in set(ticks)]
    add("guards_hold_instead_of_thrashing", len(held_no_dir) >= 1, f"ticks with held rules and no directive={held_no_dir}")

    # 8 escalation packet
    esc = by_action.get("pause_escalate", [])
    esc_ok = False
    detail = "no pause_escalate"
    if esc:
        e = esc[-1]["data"]
        pkt = e.get("escalation", {})
        esc_ok = (
            directives[-1]["data"]["action"] == "pause_escalate"
            and run["status"] == "ESCALATED"
            and run["result"]["level"] == 4
            and pkt.get("reason_code") == "blocker_unresolved"
            and pkt.get("blocker", {}).get("signature") == "auth_required:api_x"
            and len(pkt.get("options", [])) >= 2
            and len(pkt.get("tried", [])) >= 3
            and pkt.get("preserve", {}).get("partial_results") is True
        )
        detail = f"tick={esc[-1]['tick']}, options={len(pkt.get('options', []))}, tried={len(pkt.get('tried', []))}"
    add("escalation_packet_complete", esc_ok, detail)

    # 9 outcomes include effective and ineffective
    verdicts = [o["data"]["verdict"] for o in outcomes]
    ineff = [o for o in outcomes if o["data"]["verdict"] == "ineffective"]
    out_ok = ("effective" in verdicts and "ineffective" in verdicts
              and any(o["data"]["action"] == "switch_strategy" for o in ineff))
    add("outcome_verdicts_discriminate", out_ok, f"effective={verdicts.count('effective')}, ineffective={verdicts.count('ineffective')}")

    # 10 determinism + JSONL roundtrip
    second = run_simulation()
    det_ok = json.dumps(run["events"], ensure_ascii=False, sort_keys=True) == json.dumps(second["events"], ensure_ascii=False, sort_keys=True)
    add("replay_deterministic", det_ok, f"{len(events)} events identical across two runs")

    round_ok = True
    for ev in events_for_replay:
        line = json.dumps(ev, ensure_ascii=False, sort_keys=True)
        if json.loads(line) != ev:
            round_ok = False
    add("replay_jsonl_roundtrip", round_ok, f"{len(events_for_replay)} lines stable under json.dumps/json.loads")

    return checks


def format_summary(run: Dict[str, Any]) -> str:
    events = run["events"]
    out: List[str] = []
    for ev in events:
        if ev["kind"] == "level":
            d = ev["data"]
            out.append(f"  [tick {ev['tick']:>2}] LEVEL {d['from']}->{d['to']} ({d['to_name']}) rule={d['rule_id']}")
        elif ev["kind"] == "directive":
            d = ev["data"]
            out.append(f"  [tick {ev['tick']:>2}] DIRECTIVE {d['directive_id']} {d['action']} [{d['rule_id']}] :: {d['reason']}")
        elif ev["kind"] == "applied":
            d = ev["data"]
            eff = json.dumps(d["effect"], ensure_ascii=False)
            out.append(f"           applied {d['action']} -> {eff}")
        elif ev["kind"] == "outcome":
            d = ev["data"]
            out.append(f"  [tick {ev['tick']:>2}] OUTCOME {d['directive_id']} {d['action']} -> {d['verdict']}")
    res = run["result"]
    out.append("")
    out.append("--- Summary ---")
    out.append(f"status: {res['status']} at tick {res['ticks']} (level {res['level']} {res['level_name']})")
    out.append(f"tokens: {res['tokens_used']:.0f} / {res['token_limit']:.0f} ({res['budget_used_ratio']:.1%}), final forecast_pressure={res['forecast_pressure']:.2f}")
    lv_path = [0] + [ev["data"]["to"] for ev in events if ev["kind"] == "level"]
    out.append(f"level path: {' -> '.join(str(x) for x in lv_path)}")
    out.append(f"directives: {json.dumps(res['directive_counts'], ensure_ascii=False)}")
    final_metrics = res["metrics_final"]
    out.append(f"final metrics: context_fill={final_metrics['context_fill']}, failure_temperature={final_metrics['failure_temperature']}, retry_rate={final_metrics['retry_rate']}, consecutive_failures={final_metrics['consecutive_failures']}")
    return "\n".join(out)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Agent Director deterministic long-task simulation")
    parser.add_argument("--replay-out", default="", help="optional path to write JSONL audit replay")
    args = parser.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    run = run_simulation()
    replay_events: List[Dict[str, Any]] = []
    if args.replay_out:
        text = "\n".join(json.dumps(ev, ensure_ascii=False, sort_keys=True) for ev in run["events"]) + "\n"
        Path(args.replay_out).write_text(text, encoding="utf-8")
        replay_events = [json.loads(line) for line in text.splitlines() if line.strip()]

    print("=== Agent Director demo (policy director-v1) ===")
    print(format_summary(run))

    checks = run_checks(run, replay_events if args.replay_out else run["events"])
    passed = sum(1 for _, ok, _ in checks if ok)
    print("")
    print("--- Acceptance checks ---")
    for name, ok, detail in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"checks: {passed}/{len(checks)} PASS")
    if args.replay_out:
        print(f"replay: {args.replay_out} ({len(run['events'])} lines JSONL)")
    failed = [name for name, ok, _ in checks if not ok]
    if failed:
        print("FAILED:", ", ".join(failed))
        return 1
    print("exit 0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
