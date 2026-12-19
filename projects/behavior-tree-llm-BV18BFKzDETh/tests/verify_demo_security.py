# -*- coding: utf-8 -*-
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEMO = (ROOT / "demo" / "index.html").resolve().as_uri()

def main():
    errs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        pg.set_default_timeout(6000)
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
        pg.goto(DEMO); pg.wait_for_selector('[data-testid="town-map"]')
        pg.click('[data-testid="btn-llm-settings"]')
        pg.wait_for_selector('[data-testid="modal-llm"].is-open')
        pg.check('input[name="llm-mode"][value="remote"]')
        pg.fill('#llm-endpoint', 'http://example.com/v1/chat/completions')
        pg.fill('#llm-key', 'sk-test-secret')
        pg.click('[data-testid="btn-apply-llm"]')
        err = pg.locator('#llm-form-error')
        assert err.is_visible(), "error should be visible for http endpoint"
        txt = err.inner_text()
        assert ('https' in txt) and ('明文' in txt), txt
        st = pg.evaluate("window.__btDemo.getState()")
        assert st['llmMode'] == 'offline', st.get('llmMode')
        print("PASS | non-local http endpoint rejected:", txt)
        # userinfo bypass attempt (host is attacker.example)
        pg.fill('#llm-endpoint', 'http://127.0.0.1:8080@attacker.example/v1')
        pg.click('[data-testid="btn-apply-llm"]')
        pg.wait_for_timeout(200)
        assert err.is_visible(), "userinfo bypass should be rejected"
        st_u = pg.evaluate("window.__btDemo.getState()")
        assert st_u['llmMode'] == 'offline', st_u
        print("PASS | userinfo bypass rejected")
        # localhost http with no key allowed
        pg.fill('#llm-endpoint', 'http://127.0.0.1:8000/v1/chat/completions')
        pg.fill('#llm-key', '')
        pg.click('[data-testid="btn-apply-llm"]')
        pg.wait_for_timeout(200)
        st2 = pg.evaluate("window.__btDemo.getState()")
        assert st2['llmMode'] == 'remote', st2.get('llmMode')
        print("PASS | localhost http (no key) allowed")
        # https allowed with key
        pg.click('[data-testid="btn-llm-settings"]')
        pg.wait_for_selector('[data-testid="modal-llm"].is-open')
        pg.check('input[name="llm-mode"][value="remote"]')
        pg.fill('#llm-endpoint', 'https://api.example.com/v1/chat/completions')
        pg.fill('#llm-key', 'sk-test-secret')
        pg.click('[data-testid="btn-apply-llm"]')
        pg.wait_for_timeout(200)
        st3 = pg.evaluate("window.__btDemo.getState()")
        assert st3['llmMode'] == 'remote', st3.get('llmMode')
        print("PASS | https endpoint accepted")
        b.close()
    assert not errs, errs
    print("DEMO SECURITY: PASS")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
