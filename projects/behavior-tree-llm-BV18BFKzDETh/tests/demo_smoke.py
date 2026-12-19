#!/usr/bin/env python3
"""Playwright smoke test for behavior-tree-llm-BV18BFKzDETh single-file demo."""

from __future__ import annotations

import json
import struct
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "demo" / "index.html"
SHOTS = ROOT / "docs" / "screenshots"
DESKTOP_SHOT = SHOTS / "demo-desktop.png"
MOBILE_SHOT = SHOTS / "demo-mobile.png"


def check(condition: bool, label: str, detail: str = "") -> None:
    if not condition:
        raise AssertionError(label + (f": {detail}" if detail else ""))
    suffix = f" — {detail}" if detail else ""
    print(f"[PASS] {label}{suffix}")


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    return struct.unpack(">II", header[16:24])


def main() -> int:
    started = time.time()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    SHOTS.mkdir(parents=True, exist_ok=True)
    check(HTML.exists(), "demo/index.html exists", str(HTML))

    console_errors: list[str] = []
    page_errors: list[str] = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
        page = context.new_page()
        page.on("console", lambda msg: console_errors.append(f"console.{msg.type}: {msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errors.append(f"pageerror: {err}"))

        page.goto(HTML.as_uri(), wait_until="load")
        page.wait_for_selector('[data-testid="town-map"]')
        page.wait_for_selector('[data-testid="leader-token-xiaoxia"]')
        check(page.title() == "常磐夜巡 · AI TOWN 行为树工坊", "page title", page.title())

        token_count = page.locator('[data-testid^="leader-token-"]').count()
        roster_count = page.locator('[data-testid^="select-leader-"]').count()
        building_count = page.locator('[data-testid^="gym-building-"]').count()
        check(token_count == 8 and roster_count == 8 and building_count == 8, "8 leaders / tokens / gyms", f"{roster_count} roster, {token_count} tokens, {building_count} gyms")

        api_keys = page.evaluate("Object.keys(window.__btDemo)")
        for key in ("getState", "generate", "tick", "setLeader", "reset"):
            check(key in api_keys, f"debug API exposes {key}")

        # 1. select leader
        page.click('[data-testid="select-leader-xiaoxia"]')
        check("小霞" in page.locator('[data-testid="target-chip"]').inner_text(), "select Xiaoxia updates target", page.locator('[data-testid="target-chip"]').inner_text())

        # 2. invalid instruction -> validation error, no tree mounted
        page.fill('[data-testid="intent-input"]', "???")
        page.click('[data-testid="btn-generate"]')
        page.wait_for_selector('[data-testid="compiler-status"].is-error')
        bad_status = page.locator('[data-testid="compiler-status"]').inner_text().replace("\n", " ")
        check("编译校验失败" in bad_status, "invalid intent shows validation error", bad_status)
        check(page.locator('[data-testid="tree-svg"] [data-node-id]').count() == 0, "invalid intent mounts no tree")
        check(page.evaluate("window.__btDemo.getState().tree") is None, "debug state has no tree after rejection")

        # 3. preset example + generate
        page.click('[data-testid="example-1"]')
        intent_value = page.locator('[data-testid="intent-input"]').input_value()
        check("血量低于 30%" in intent_value, "preset example-1 fills textarea", intent_value)
        page.click('[data-testid="btn-generate"]')
        page.wait_for_selector('[data-testid="tree-svg"] [data-node-id]')
        page.wait_for_function("document.querySelector('[data-testid=compiler-status]').dataset.status === 'ok'")
        state = page.evaluate("window.__btDemo.getState()")
        node_count = page.locator('[data-testid="tree-svg"] [data-node-id]').count()
        stats = state["treeStats"]
        tree = state["tree"]
        check(node_count >= 12, "generated tree SVG nodes rendered", f"{node_count} nodes")
        check(state["compileStatus"]["kind"] == "ok" and "校验通过" in state["compileStatus"]["text"], "compiler status is validation-passed", state["compileStatus"]["text"])
        check(tree["root"]["type"] == "RepeatForever", "root node is RepeatForever")
        check(tree["root"]["child"]["type"] == "Selector", "priority layer is Selector")
        check(stats["depth"] <= 8 and stats["count"] <= 40, "tree respects depth/count limits", f"depth={stats['depth']}, count={stats['count']}")
        check(all(stats["jev"][mode] >= 1 for mode in ("noul", "choice", "score")), "tree contains Noul + Choice + Score", json.dumps(stats["jev"]))
        check(state["leader"]["needsReplan"] is False, "fresh compile clears replan flag")

        # validator gates
        gates = page.evaluate(
            """() => {
              const v = window.__btDemo.validateTree;
              const deepRoot = {id:'r', type:'RepeatForever', child:{id:'a0', type:'Inverter', child:null}};
              let cur = deepRoot.child;
              for (let i = 1; i <= 9; i++) { const next = {id:'a' + i, type:'Inverter', child:null}; cur.child = next; cur = next; }
              cur.child = {id:'leaf', type:'Action', tool:'patrolTown'};
              const wide = {id:'w', type:'Selector', children:[]};
              for (let i = 0; i < 42; i++) wide.children.push({id:'c' + i, type:'Action', tool:'patrolTown'});
              return {
                unknown: v({id:'r', type:'RepeatForever', child:{id:'x', type:'Loop'}}),
                missingTool: v({id:'r', type:'RepeatForever', child:{id:'x', type:'Action', tool:'flyToMoon'}}),
                tooDeep: v(deepRoot),
                tooMany: v({id:'r', type:'RepeatForever', child:wide}),
                missingJev: v({id:'r', type:'RepeatForever', child:{id:'x', type:'Action', tool:'patrolTown'}})
              };
            }"""
        )
        check(not gates["unknown"]["ok"] and any("未知节点类型" in e for e in gates["unknown"]["errors"]), "validator rejects unknown node type")
        check(not gates["missingTool"]["ok"] and any("不存在的动作工具" in e for e in gates["missingTool"]["errors"]), "validator rejects missing tool")
        check(not gates["tooDeep"]["ok"] and any("深度超过上限" in e for e in gates["tooDeep"]["errors"]), "validator rejects depth > 8")
        check(not gates["tooMany"]["ok"] and any("节点数" in e for e in gates["tooMany"]["errors"]), "validator rejects node count > 40")
        check(not gates["missingJev"]["ok"] and any("缺少 Jev" in e for e in gates["missingJev"]["errors"]), "validator enforces Jev tri-primitives")

        # 4. collapsible JSON
        details_open_before = page.evaluate("document.querySelector('[data-testid=tree-json-details]').open")
        check(details_open_before is False, "tree JSON details collapsed by default")
        page.locator('[data-testid="tree-json-details"] summary').click()
        page.wait_for_function("document.querySelector('[data-testid=tree-json-details]').open === true")
        json_text = page.locator('[data-testid="tree-json"]').inner_text()
        parsed_json = json.loads(json_text)
        check(parsed_json["root"]["id"] == "root", "collapsible JSON parses and contains tree root", f"{len(json_text)} chars")
        page.locator('[data-testid="tree-json-details"] summary').click()

        # tool catalog + LLM settings modals
        page.click('[data-testid="btn-tool-catalog"]')
        page.wait_for_selector('[data-testid="modal-catalog"].is-open')
        catalog_text = page.locator('[data-testid="modal-catalog"]').inner_text()
        check("healPokemon" in catalog_text and "isLowHealth" in catalog_text and "preconditions" in catalog_text, "tool catalog modal lists tools and preconditions")
        page.locator('[data-testid="modal-catalog"] [data-close-modal]').first.click()
        page.wait_for_function("!document.querySelector('[data-testid=modal-catalog]').classList.contains('is-open')")

        page.click('[data-testid="btn-llm-settings"]')
        page.wait_for_selector('[data-testid="modal-llm"].is-open')
        offline_checked = page.locator('input[name="llm-mode"][value="offline"]').is_checked()
        check(offline_checked, "LLM settings modal defaults to offline rules")
        page.locator('[data-testid="modal-llm"] [data-close-modal]').first.click()
        page.wait_for_function("!document.querySelector('[data-testid=modal-llm]').classList.contains('is-open')")

        # 5. three ticks
        logs_before = page.locator('[data-testid="log-list"] .log-item').count()
        hp_before = int(page.locator('[data-bb-field="hp"]').inner_text())
        transform_before = page.locator('[data-testid="leader-token-xiaoxia"]').evaluate("el => el.style.transform")
        for _ in range(3):
            page.click('[data-testid="btn-tick"]')
            page.wait_for_timeout(80)
        state = page.evaluate("window.__btDemo.getState()")
        logs_after = page.locator('[data-testid="log-list"] .log-item').count()
        hp_after = int(page.locator('[data-bb-field="hp"]').inner_text())
        transform_after = page.locator('[data-testid="leader-token-xiaoxia"]').evaluate("el => el.style.transform")
        active_nodes = page.locator('[data-testid="tree-svg"] .tree-node.is-active-path').count()
        current_nodes = page.locator('[data-testid="tree-svg"] .tree-node.is-current').count()
        check(state["tick"] == 3, "three Tick clicks advanced tick counter", f"tick={state['tick']}")
        check(logs_after >= logs_before + 3, "execution log grows with ticks", f"{logs_before} -> {logs_after}")
        check(hp_after != hp_before, "blackboard HP changes across ticks", f"{hp_before} -> {hp_after}")
        check(transform_after != transform_before, "leader token moves on map", f"{transform_before} -> {transform_after}")
        check(active_nodes > 0 and current_nodes == 1, "SVG tree highlights active path and current leaf", f"active={active_nodes}, current={current_nodes}")
        check(page.locator('[data-testid="blackboard"]').is_visible() and page.locator('[data-testid="decision-cards"]').is_visible(), "blackboard and decision cards visible")
        check(state["leader"]["lastInnerStatus"] == "SUCCESS", "patrol branch succeeds", f"path={' > '.join(state['leader']['activePath'])}")
        print(f"[INFO] after 3 ticks: hp {hp_before} -> {hp_after}, logs {logs_before} -> {logs_after}, token {transform_before} -> {transform_after}")

        # play/pause/speed
        page.click('[data-testid="btn-speed-2"]')
        check(page.evaluate("window.__btDemo.getState().speed") == 2, "speed button switches to 2x")
        page.click('[data-testid="btn-play"]')
        page.wait_for_timeout(80)
        check(page.evaluate("window.__btDemo.getState().playing") is True, "play button starts heartbeat")
        check("暂停" in page.locator('[data-testid="btn-play"]').inner_text(), "play button toggles to 暂停", page.locator('[data-testid="btn-play"]').inner_text().strip())
        page.click('[data-testid="btn-play"]')
        check(page.evaluate("window.__btDemo.getState().playing") is False, "second play click pauses heartbeat")
        page.click('[data-testid="btn-speed-1"]')

        # 6. challenge event -> battle tick -> Jev cards
        page.click('[data-testid="btn-event-challenge"]')
        state = page.evaluate("window.__btDemo.getState()")
        check(state["leader"]["challenger"] is True and state["leader"]["needsReplan"] is True, "challenge event updates blackboard and marks replan")
        page.click('[data-testid="btn-tick"]')
        page.wait_for_timeout(720)
        state = page.evaluate("window.__btDemo.getState()")
        check(state["tick"] == 4 and state["leader"]["phase"] == "战斗中", "challenge tick enters battle", f"phase={state['leader']['phase']}, hp={state['leader']['hp']}")
        check(state["leader"]["activePath"][-1] == "battle_action", "active path ends at counterMove", " > ".join(state["leader"]["activePath"]))
        jev_text = page.locator('[data-testid="decision-cards"]').inner_text()
        placeholders = page.locator('[data-testid="decision-cards"] .is-placeholder').count()
        check(placeholders == 0, "all three Jev cards populated")
        check("是" in jev_text and "水枪" in jev_text and "×2" in jev_text, "Jev Noul/Choice/Score show battle outputs", " ".join(jev_text.split())[:160])
        check(state["decisions"]["choice"]["outputText"] == "水枪 ×2", "Jev Choice picks super-effective Water Gun")
        check(page.locator('[data-testid="btn-auto-replan"]').evaluate("el => el.classList.contains('is-urgent')"), "auto-replan button becomes urgent after event")

        # 7. desktop screenshot (battle state with populated Jev cards and active path)
        page.wait_for_timeout(180)
        page.screenshot(path=str(DESKTOP_SHOT))
        dims = png_size(DESKTOP_SHOT)
        check(dims == (1280, 800), "desktop screenshot saved at 1280x800", f"{DESKTOP_SHOT.name} {dims[0]}x{dims[1]}")
        doc_dims = page.evaluate("({sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight, iw: innerWidth, ih: innerHeight})")
        check(doc_dims["sw"] == 1280 and doc_dims["sh"] == 800, "desktop viewport has no page scrollbars", json.dumps(doc_dims))

        # 8. mobile screenshot at 390x844
        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(520)
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=str(MOBILE_SHOT))
        dims_mobile = png_size(MOBILE_SHOT)
        check(dims_mobile == (390, 844), "mobile screenshot saved at 390x844", f"{MOBILE_SHOT.name} {dims_mobile[0]}x{dims_mobile[1]}")
        mobile_dims = page.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth})")
        check(mobile_dims["sw"] <= mobile_dims["iw"], "no horizontal overflow at 390px", json.dumps(mobile_dims))

        # 9. 320px narrow check
        page.set_viewport_size({"width": 320, "height": 720})
        page.wait_for_timeout(300)
        narrow = page.evaluate(
            """() => {
              const panels = Array.from(document.querySelectorAll('.panel-head'));
              const clipped = [];
              panels.forEach((head) => {
                const box = head.getBoundingClientRect();
                head.querySelectorAll('.pill, .bb-person, .panel-title, .panel-index').forEach((el) => {
                  const r = el.getBoundingClientRect();
                  if (r.width > 0 && r.right > box.right + 1) clipped.push(el.textContent.trim().slice(0, 24));
                });
              });
              return { sw: document.documentElement.scrollWidth, iw: innerWidth, clipped };
            }"""
        )
        check(narrow["sw"] <= narrow["iw"], "no horizontal overflow at 320px", json.dumps(narrow))
        check(len(narrow["clipped"]) == 0, "no clipped header pills at 320px", json.dumps(narrow["clipped"], ensure_ascii=False))

        # 10. back to desktop: auto-replan from event
        page.set_viewport_size({"width": 1280, "height": 800})
        page.wait_for_timeout(250)
        logs_before_replan = page.locator('[data-testid="log-list"] .log-item').count()
        page.click('[data-testid="btn-auto-replan"]')
        page.wait_for_function("document.querySelector('[data-testid=compiler-status] .status-text').textContent.includes('重规划完成')")
        page.wait_for_timeout(100)
        state = page.evaluate("window.__btDemo.getState()")
        replan_logs = page.evaluate("window.__btDemo.getState().logs.map(x => x.text)")
        check(state["leader"]["needsReplan"] is False, "auto-replan clears replan flag")
        check(any("重规划" in text for text in replan_logs), "auto-replan writes compile log", replan_logs[0])
        check(state["tree"] is not None and state["treeStats"]["jev"]["noul"] >= 1 and state["treeStats"]["jev"]["choice"] >= 1 and state["treeStats"]["jev"]["score"] >= 1, "replanned tree mounted with Jev nodes", f"{state['treeStats']['count']} nodes / depth {state['treeStats']['depth']}")
        check(page.locator('[data-testid="tree-svg"] [data-node-id]').count() == state["treeStats"]["count"], "SVG re-rendered for replaced tree")
        print(f"[INFO] auto-replan intent: {page.locator('[data-testid="intent-input"]').input_value()}")
        print(f"[INFO] auto-replan logs before/after: {logs_before_replan} -> {page.locator('[data-testid="log-list"] .log-item').count()}")

        # 11. failure path: rain on a tree without weather branch -> FAILURE -> replan -> shelter
        page.click('[data-testid="btn-reset"]')
        page.wait_for_timeout(100)
        check(page.evaluate("window.__btDemo.getState().tick") == 0, "reset returns tick to 0")
        page.click('[data-testid="example-1"]')
        page.click('[data-testid="btn-generate"]')
        page.wait_for_function("document.querySelector('[data-testid=compiler-status]').dataset.status === 'ok'")
        page.click('[data-testid="btn-event-weather"]')
        page.click('[data-testid="btn-tick"]')
        page.wait_for_timeout(120)
        state = page.evaluate("window.__btDemo.getState()")
        fail_logs = page.evaluate("window.__btDemo.getState().logs.map(x => x.text)")
        check(state["weather"] == "rain" and state["leader"]["lastInnerStatus"] == "FAILURE", "weather change causes subtree FAILURE", f"inner={state['leader']['lastInnerStatus']}")
        check(any("子树 FAILURE" in text for text in fail_logs), "failure writes error log", fail_logs[0])
        check(page.locator('[data-testid="btn-auto-replan"]').evaluate("el => el.classList.contains('is-urgent')"), "failure highlights auto-replan")
        page.click('[data-testid="btn-auto-replan"]')
        page.wait_for_function("document.querySelector('[data-testid=compiler-status] .status-text').textContent.includes('重规划完成')")
        page.click('[data-testid="btn-tick"]')
        page.wait_for_timeout(150)
        state = page.evaluate("window.__btDemo.getState()")
        check(state["leader"]["lastInnerStatus"] == "SUCCESS" and state["leader"]["phase"] == "避雨", "replanned tree handles rain", f"phase={state['leader']['phase']}, inner={state['leader']['lastInnerStatus']}")
        check("避雨" in page.locator('[data-testid="tree-path-text"]').inner_text(), "SVG path bar shows weather branch", page.locator('[data-testid="tree-path-text"]').inner_text())

        # 12. reset + debug API check
        state = page.evaluate("window.__btDemo.reset()")
        check(state["tick"] == 0 and state["tree"] is None and state["leader"]["hp"] == 86, "reset restores initial town state")
        api_result = page.evaluate("async () => { const r = await window.__btDemo.generate(window.__btDemo.examples[0]); const s = window.__btDemo.tick(); return { ok: r.ok, nodes: r.stats.count, tick: s.tick, leader: s.selectedId }; }")
        check(api_result["ok"] is True and api_result["tick"] == 1, "window.__btDemo generate/tick API works", json.dumps(api_result))
        page.evaluate("window.__btDemo.reset()")

        # 13. reduced motion
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(100)
        motion = page.evaluate("(() => { const star = document.querySelector('.town-svg .star'); return { animation: getComputedStyle(star).animationName, transition: getComputedStyle(document.querySelector('.leader-token')).transitionDuration }; })()")
        check(motion["animation"] == "none" and motion["transition"] == "0s", "prefers-reduced-motion disables animations/transitions", json.dumps(motion))

        check(len(console_errors) == 0, "no console errors", json.dumps(console_errors, ensure_ascii=False))
        check(len(page_errors) == 0, "no uncaught page errors", json.dumps(page_errors, ensure_ascii=False))
        browser.close()

    elapsed = time.time() - started
    print("")
    print("=== SMOKE RESULT: ALL PASS ===")
    print(f"elapsed: {elapsed:.2f}s")
    print(f"desktop screenshot: {DESKTOP_SHOT}")
    print(f"mobile screenshot:  {MOBILE_SHOT}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] {type(exc).__name__}: {exc}")
        raise

