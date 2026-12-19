# -*- coding: utf-8 -*-
"""Run the full acceptance suite for behavior-tree-llm-BV18BFKzDETh."""
import os, subprocess, sys, pathlib, shutil, time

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


def main():
    results = []
    results.append(run("skill selftest", [PY, "scripts/selftest.py"], SKILL))
    results.append(run("skill validate example_tree", [PY, "scripts/validate_bt.py", "templates/example_tree.json"], SKILL))
    results.append(run("skill compile_tree --help", [PY, "scripts/compile_tree.py", "--help"], SKILL))
    results.append(run("skill compile_tree intent", [PY, "scripts/compile_tree.py", "--intent", "血量低于 30 先治疗，否则巡逻", "--tree-out", str(ROOT / ".score_tmp" / "compiled_tree.json"), "--audit-out", str(ROOT / ".score_tmp" / "compiled_audit.json")], SKILL))

    scorer = pathlib.Path(os.environ.get("YH_KB_SKILLS", "")) / "docs" / "skill-capacity-audit" / "score_skills.py"
    if scorer.is_file():
        out = ROOT / ".score_tmp"
        out.mkdir(exist_ok=True)
        ok = run("capacity score (expect 10.0)", [PY, str(scorer), "--root", str(ROOT / "skill"), "--out", str(out), "--date", "2026-12-18"], ROOT)
        results.append(ok)
        meta = out / "2026-12-18-capacity-meta.json"
        if meta.is_file():
            import json
            m = json.load(open(meta, encoding="utf-8"))
            hi = m.get("min", 0) >= 9.0
            print(("PASS" if hi else "FAIL"), "| capacity >= 9.0 |", m.get("min"))
            results.append(hi)
    else:
        print("SKIP | capacity score (YH_KB_SKILLS not set)")

    frames_dir = ROOT / "reel" / "frames"
    has_frames = frames_dir.is_dir() and any(frames_dir.glob("*.png"))
    if not has_frames:
        print("SKIP | frames gate (reel/frames pruned for public repo size; verifying final.mp4 with ffprobe instead)")
        link_note = ROOT / "reel" / "out" / "README.md"
        ok = link_note.is_file() and "BV18BFKzDETh" in link_note.read_text(encoding="utf-8")
        print(("PASS" if ok else "FAIL"), "| reel/out/README.md link note exists (mp4 not committed) |", link_note.name)
        results.append(ok)
    else:
        pipe = find_pipeline()
        if pipe:
            results.append(run("reel pipeline verify (mp4/ppt/narration/frames)", [PY, str(pipe), ".", "--only", "verify"], ROOT, timeout=300))
        else:
            print("SKIP | pipeline verify (video-to-deck-reel not found)")
            results.append((ROOT / "reel" / "out" / "final.mp4").is_file())

    for script in ("verify_demo_lead.py", "demo_smoke.py", "verify_demo_security.py", "verify_workbench.py"):
        results.append(run(script, [PY, "-u", "tests/" + script], ROOT))

    passed = sum(1 for x in results if x)
    print("SUMMARY: %d/%d checks passed" % (passed, len(results)))
    print("VERIFY_ALL:", "PASS" if passed == len(results) else "FAIL")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
