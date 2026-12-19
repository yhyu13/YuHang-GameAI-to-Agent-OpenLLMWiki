# -*- coding: utf-8 -*-
import json, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEMO = (ROOT / "demo" / "index.html").resolve().as_uri()
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
RESULTS = []

def check(cond, label, detail=""):
    RESULTS.append((bool(cond), label, detail))
    print(("PASS" if cond else "FAIL"), "|", label, "|", detail, flush=True)

def main():
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.set_default_timeout(8000)
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("PAGEERROR: " + str(e)))
        page.goto(DEMO)
        page.wait_for_selector('[data-testid="town-map"]')
        check(page.title() == "常磐夜巡 · AI TOWN 行为树工坊", "title", page.title())
        check(page.locator('[data-testid^="leader-token-"]').count() == 8, "8 leader tokens")
        check(page.locator('[data-testid^="select-leader-"]').count() == 8, "8 leader roster buttons")
        check(page.locator('[data-testid^="gym-building-"]').count() == 8, "8 gym buildings")
        api = page.evaluate("Object.keys(window.__btDemo)")
        check(all(k in api for k in ["getState","generate","tick","setLeader","reset"]), "debug API", ",".join(api))

        page.click('[data-testid="select-leader-xiaoxia"]')
        check("小霞" in page.locator('[data-testid="target-chip"]').inner_text(), "select 小霞", page.locator('[data-testid="target-chip"]').inner_text())

        page.fill('[data-testid="intent-input"]', "???")
        page.click('[data-testid="btn-generate"]')
        page.wait_for_selector('[data-testid="compiler-status"].is-error')
        check(page.locator('[data-testid="tree-svg"] [data-node-id]').count() == 0, "invalid intent mounts no tree")

        page.click('[data-testid="example-1"]')
        val = page.locator('[data-testid="intent-input"]').input_value()
        check("血量低于" in val, "example-1 fills textarea", val[:40])
        page.click('[data-testid="btn-generate"]')
        page.wait_for_function("document.querySelector('[data-testid=compiler-status]').dataset.status === 'ok'")
        nodes = page.locator('[data-testid="tree-svg"] [data-node-id]').count()
        check(nodes >= 12, "tree svg nodes", f"{nodes}")
        st = page.locator('[data-testid="compiler-status"]').inner_text()
        check("校验通过" in st, "compiler status ok", " ".join(st.split())[:80])
        tj = page.evaluate("document.querySelector('[data-testid=tree-json]').textContent || ''")
        check(tj.find('"root"') >= 0, "tree json present", f"len={len(tj)}")

        before = page.evaluate("window.__btDemo.getState()")
        logs0 = page.locator('[data-testid="log-item"]').count()
        for _ in range(3):
            page.click('[data-testid="btn-tick"]'); page.wait_for_timeout(260)
        after = page.evaluate("window.__btDemo.getState()")
        logs1 = page.locator('[data-testid="log-item"]').count()
        check(after["tick"] == before["tick"] + 3, "3 ticks advance counter", f'{before["tick"]}->{after["tick"]}')
        check(logs1 > logs0, "logs grow", f"{logs0}->{logs1}")
        check(after["leader"]["hp"] != before["leader"]["hp"], "blackboard hp changes", f'{before["leader"]["hp"]}->{after["leader"]["hp"]}')
        check(page.locator('[data-testid="blackboard"]').is_visible(), "blackboard visible")
        check(page.locator('[data-testid="decision-cards"]').is_visible(), "decision cards visible")

        page.click('[data-testid="btn-event-challenge"]')
        check(page.evaluate("window.__btDemo.getState().leader.challenger") is True, "challenge event sets challenger")
        page.click('[data-testid="btn-tick"]'); page.wait_for_timeout(400)
        s2 = page.evaluate("window.__btDemo.getState()")
        check(s2["leader"]["phase"] == "战斗中", "tick enters battle", s2["leader"]["phase"])
        dec = page.locator('[data-testid="decision-cards"]').inner_text()
        check("水枪" in dec, "Jev Choice picks 水枪", " ".join(dec.split())[:90])

        page.click('[data-testid="btn-auto-replan"]')
        page.wait_for_function("document.querySelector('[data-testid=compiler-status] .status-text').textContent.includes('重规划完成')")
        check(True, "auto-replan completes")

        page.click('[data-testid="btn-play"]'); page.wait_for_timeout(700)
        playing = page.evaluate("window.__btDemo.getState().playing")
        page.click('[data-testid="btn-play"]'); page.wait_for_timeout(200)
        paused = page.evaluate("window.__btDemo.getState().playing")
        check(playing is True and paused is False, "play/pause toggles", f"{playing}->{paused}")

        page.screenshot(path=str(SHOTS / "demo-desktop.png"))
        m = browser.new_page(viewport={"width": 390, "height": 844})
        m.goto(DEMO); m.wait_for_timeout(900)
        ov = m.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        check(ov <= 2, "mobile 390px no horizontal overflow", f"{ov}px")
        m.screenshot(path=str(SHOTS / "demo-mobile.png"))
        m.close()
        browser.close()
    check(len(errors) == 0, "console errors == 0", json.dumps(errors[:2], ensure_ascii=False))
    fails = [r for r in RESULTS if not r[0]]
    print("TOTAL", len(RESULTS), "FAIL", len(fails), flush=True)
    print("DEMO ACCEPTANCE:", "PASS" if not fails else "FAIL", flush=True)
    return 0 if not fails else 1

if __name__ == "__main__":
    raise SystemExit(main())
