# -*- coding: utf-8 -*-
"""Acceptance suite for behavior-tree-llm-BV18BFKzDETh (public-repo friendly)."""
import json
import os
import pathlib
import subprocess
import sys
import time
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT / "skill" / "game-ai-behavior-tree-llm"
PY = sys.executable
ENV = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")


def run(name, cmd, cwd, timeout=600):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=str(cwd), env=ENV, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=timeout)
    ok = p.returncode == 0
    tail = (p.stdout or "") + ((p.stderr or "") if not ok else "")
    tail = "\n".join([ln for ln in tail.splitlines() if ln.strip()][-3:])
    print(("PASS" if ok else "FAIL"), "|", name, "| %.1fs" % (time.time() - t0), "|", tail.replace("\n", " / ")[:260])
    return ok


def find_pipeline():
    cands = [
        pathlib.Path(os.environ.get("APPDATA", "")) / "Cindy" / "codex-home" / "skills" / "xdt-agents" / "video-to-deck-reel" / "scripts" / "pipeline.py",
        pathlib.Path.home() / ".agents" / "skills" / "video-to-deck-reel" / "scripts" / "pipeline.py",
    ]
    for c in cands:
        if c.is_file():
            return c
    return None


def check_pptx():
    pptx = ROOT / "ppt" / "deck.pptx"
    if not pptx.is_file():
        print("FAIL | ppt/deck.pptx exists | missing")
        return False
    try:
        with zipfile.ZipFile(pptx) as zf:
            slides = [n for n in zf.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        ok = len(slides) >= 10
        print(("PASS" if ok else "FAIL"), "| ppt/deck.pptx valid zip with >=10 slides |", len(slides))
        return ok
    except Exception as exc:
        print("FAIL | ppt/deck.pptx readable zip |", exc)
        return False


def main():
    results = []
    skipped = []

    results.append(run("skill selftest", [PY, "scripts/selftest.py"], SKILL))
    results.append(run("skill validate example_tree", [PY, "scripts/validate_bt.py", "templates/example_tree.json"], SKILL))
    results.append(run("skill compile_tree --help", [PY, "scripts/compile_tree.py", "--help"], SKILL))
    tmp = ROOT / ".score_tmp"
    tmp.mkdir(exist_ok=True)
    results.append(run("skill compile_tree intent", [PY, "scripts/compile_tree.py", "--intent", "血量低于 30 先治疗，否则巡逻", "--tree-out", str(tmp / "compiled_tree.json"), "--audit-out", str(tmp / "compiled_audit.json")], SKILL))

    scorer = pathlib.Path(os.environ.get("YH_KB_SKILLS", "")) / "docs" / "skill-capacity-audit" / "score_skills.py"
    if scorer.is_file():
        ok = run("capacity score (expect 10.0)", [PY, str(scorer), "--root", str(ROOT / "skill"), "--out", str(tmp), "--date", "2026-12-18"], ROOT)
        results.append(ok)
        meta = tmp / "2026-12-18-capacity-meta.json"
        if meta.is_file():
            m = json.load(open(meta, encoding="utf-8"))
            hi = m.get("min", 0) >= 9.0
            print(("PASS" if hi else "FAIL"), "| capacity >= 9.0 |", m.get("min"))
            results.append(hi)
    else:
        skipped.append("capacity score (YH_KB_SKILLS not set)")
        print("SKIP | capacity score (YH_KB_SKILLS not set; 2 checks skipped)")

    results.append(check_pptx())

    frames_dir = ROOT / "reel" / "frames"
    has_frames = frames_dir.is_dir() and any(frames_dir.glob("*.png"))
    if not has_frames:
        link_note = ROOT / "reel" / "out" / "README.md"
        ok = link_note.is_file() and "BV18BFKzDETh" in link_note.read_text(encoding="utf-8")
        print("SKIP | frames gate (reel/frames not in public repo; frames check skipped)")
        print(("PASS" if ok else "FAIL"), "| reel/out/README.md link note exists (mp4 not committed) |", link_note.name)
        results.append(ok)
        skipped.append("frames gate (frames not included)")
    else:
        pipe = find_pipeline()
        if pipe:
            results.append(run("reel pipeline verify (mp4/ppt/narration/frames)", [PY, str(pipe), ".", "--only", "verify"], ROOT, timeout=300))
        else:
            skipped.append("reel pipeline verify (video-to-deck-reel not found)")
            print("SKIP | reel pipeline verify (video-to-deck-reel not found)")

    for script in ("verify_demo_lead.py", "demo_smoke.py", "verify_demo_security.py", "verify_workbench.py"):
        results.append(run(script, [PY, "-u", "tests/" + script], ROOT))

    passed = sum(1 for x in results if x)
    extra = (" | skipped: " + ", ".join(skipped)) if skipped else ""
    print("SUMMARY: %d/%d checks passed%s" % (passed, len(results), extra))
    print("VERIFY_ALL:", "PASS" if passed == len(results) else "FAIL")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
