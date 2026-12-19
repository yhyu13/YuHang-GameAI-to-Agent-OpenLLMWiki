# -*- coding: utf-8 -*-
"""Strict acceptance for workbench/index.html: fails non-zero on any error."""
import pathlib
import sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
WB = (ROOT / "workbench" / "index.html").resolve().as_uri()
SHOTS = ROOT / ".artifacts"
SHOTS.mkdir(parents=True, exist_ok=True)
failures = []


def check(cond, label, detail=""):
    if cond:
        print("PASS |", label, ("| " + detail) if detail else "")
    else:
        failures.append(label + ((" | " + detail) if detail else ""))
        print("FAIL |", label, ("| " + detail) if detail else "")


with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1360, "height": 900})
    pg.set_default_timeout(6000)
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
    pg.goto(WB)
    pg.wait_for_timeout(700)
    title = pg.title()
    check(bool(title), "title present", title)
    check(pg.locator("#dep-graph").count() == 1, "dep graph present")
    check(pg.locator("#arch-diagram").count() == 1, "arch diagram present")
    sess = pg.locator("#sessions .sess").count()
    check(sess == 8, "8 sessions rendered", str(sess))
    rows = pg.locator("#task-body tr").count()
    check(rows >= 16, "task rows rendered", str(rows))
    check(pg.locator("#history-chart").count() == 1, "history chart present")
    kpis = " | ".join(pg.locator("#kpis .kpi").all_inner_texts())
    check("100%" in kpis and "16 / 16" in kpis, "kpis show 100% / 16 of 16", kpis.replace(chr(10), " "))
    pg.screenshot(path=str(SHOTS / "workbench-desktop.png"), full_page=True)
    m = b.new_page(viewport={"width": 390, "height": 844})
    m.goto(WB)
    m.wait_for_timeout(500)
    ov = m.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    check(ov <= 2, "mobile 390px no horizontal overflow", f"{ov}px")
    m.screenshot(path=str(SHOTS / "workbench-mobile.png"), full_page=False)
    b.close()
check(len(errs) == 0, "zero console/page errors", str(errs[:3]))
print("WORKBENCH OK" if not failures else f"WORKBENCH HAS ERRORS ({len(failures)})")
sys.exit(0 if not failures else 1)
