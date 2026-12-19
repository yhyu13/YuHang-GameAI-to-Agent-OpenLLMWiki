# -*- coding: utf-8 -*-
import json, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
WB = (ROOT / "workbench" / "index.html").resolve().as_uri()
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1360, "height": 900})
    pg.set_default_timeout(6000)
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
    pg.goto(WB); pg.wait_for_timeout(700)
    print("title:", pg.title())
    print("errors:", errs[:4])
    for sel in ["#dep-graph", "#arch-diagram", "#sessions .sess", "#task-body tr", "#history-chart"]:
        print(sel, pg.locator(sel).count())
    print("kpis:", " | ".join(pg.locator("#kpis .kpi").all_inner_texts()))
    pg.screenshot(path=str(SHOTS / "workbench-desktop.png"), full_page=True)
    m = b.new_page(viewport={"width": 390, "height": 844})
    m.goto(WB); m.wait_for_timeout(500)
    print("mobile overflow:", m.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
    m.screenshot(path=str(SHOTS / "workbench-mobile.png"), full_page=False)
    b.close()
print("WORKBENCH OK" if not errs else "WORKBENCH HAS ERRORS")
