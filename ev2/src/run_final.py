"""EV2 — PROTECTED final campaign runner (nominal 15001-15020; stress 16001-16010).

Refuses to run unless: (1) the freeze milestone exists and every frozen file matches;
(2) the freeze code hash equals the current code hash (which covers aosc_sc1.py and the
A-OSC-SC1 parameters in ev2_config.json); (3) for the stress set, the frozen readiness
records the A-OSC-SC1 generator as implemented, checked on development seeds and with its
(descriptive) role registered (decision P1b). A FINAL_LOCK is written before the first stream; a
second start with the lock only resumes MISSING units under identical hashes (technical
incident, logged), never repeats or replaces finished units. The seed token required for
final seeds is obtained only here, after these checks.
Usage: python -I ev2/src/run_final.py nominal|stress [--resume]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import freeze as FZ  # noqa: E402
import plan as PLAN  # noqa: E402
import seeds as SEEDS  # noqa: E402

OUT = PLAN.EV2 / "outputs" / "final"


def preconditions(which):
    ok, bad = FZ.verify()
    if not ok:
        raise SystemExit(f"final run refused: freeze not verified ({bad})")
    mark = json.loads(FZ.MARK.read_text(encoding="utf-8"))
    if mark["code_hash"] != PLAN.code_hash():
        raise SystemExit("final run refused: code changed after freeze")
    if which == "stress":
        r, _ = FZ.readiness()
        if r["items"].get("aosc_sc1_implemented_checked_and_role_registered") is not True:
            raise SystemExit("final run refused: A-OSC-SC1 role not registered (AOSC_SC1_SPEC.md)")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("which", choices=("nominal", "stress"))
    ap.add_argument("--resume", action="store_true"); a = ap.parse_args()
    preconditions(a.which)
    lock = OUT / f"FINAL_LOCK_{a.which}.json"
    if lock.exists() and not a.resume:
        raise SystemExit("FINAL_LOCK exists: the campaign was started; use --resume only for missing units")
    OUT.mkdir(parents=True, exist_ok=True)
    seeds = sorted(SEEDS.FINAL_NOMINAL if a.which == "nominal" else SEEDS.FINAL_STRESS)
    if not lock.exists():
        lock.write_text(json.dumps(dict(started=time.strftime("%Y-%m-%dT%H:%M:%S%z"), seeds=seeds,
                                        code_hash=PLAN.code_hash()), indent=1), encoding="utf-8")
    import arms as ARMS
    import evmetrics as MET
    import stream as STR
    sel = json.loads((PLAN.EV2 / "outputs/dev/selection.json").read_text(encoding="utf-8"))
    cat = PLAN.arms()
    run_ids = ["B0", "C_age", "B0_maxskip2", "B0_W8", "S117", "F116"] + [c for c in sel["selected"].values() if c]
    run_ids += ["C"] if "C" in cat else []
    run_ids += sorted({m["random_arm"] for m in sel.get("random_control", {}).get("matched", {}).values()})
    for s in seeds:
        f = OUT / f"{a.which}_{s}.json"
        if f.exists():
            continue                                   # finished unit: never repeated
        st = STR.stream(s, mode="final", token=SEEDS._FINAL_TOKEN,
                        scenario="nominal" if a.which == "nominal" else "aosc_sc1")
        res = {}
        for aid in run_ids:
            arm = cat[aid]
            recs = ARMS.run_m(st, arm) if arm["kind"] == "M" else ARMS.run_sf(st, arm["kind"], arm["cfg"])
            res[aid] = MET.clusters_of(recs, s, st["n_trips"], amax=arm["cfg"]["amax"])
        tmp = f.with_suffix(".tmp"); tmp.write_text(json.dumps(dict(seed=s, code_hash=PLAN.code_hash(), clusters=res)),
                                                   encoding="utf-8"); tmp.rename(f)
    (OUT / f"FINAL_DONE_{a.which}").write_text(time.strftime("%Y-%m-%dT%H:%M:%S%z"), encoding="utf-8")


if __name__ == "__main__":
    main()
