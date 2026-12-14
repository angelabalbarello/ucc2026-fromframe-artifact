"""EV2 — confirmatory analysis of the final nominal campaign (H1-H5, Bonferroni) and the
secondary contrasts (C vs B0 and vs best single; I4 - C_age). Refuses without FINAL_DONE.

Stress (A-OSC-SC1, decision P1b, D7): DESCRIPTIVE only. For each arm run in the stress
campaign, the paired difference to B0 in the same scenario is reported with one-sided 95%
bounds and a two-sided 95% interval. No gate, no confirmatory family, no selection; a
coverage loss beyond the nominal margin (lower bound of delta coverage < -0.02) is FLAGGED
as a limitation, never used to approve or reject an arm.
Usage: python -I ev2/src/analyze.py [--stress]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates as GT  # noqa: E402
import plan as PLAN  # noqa: E402
import run_final as RF  # noqa: E402
import stats as ST  # noqa: E402

STRESS_METRICS = ("coverage", "coverage_abrupt", "coverage_progressive", "off_required_per_trip",
                  "tta_ef", "alerts_per_trip", "sar12", "dsr2_raw")


def stress_descriptive(by, reps=None):
    """by: arm id -> clusters (stress campaign). Returns arm -> metric -> description."""
    reps = reps or PLAN.CFG["inference"]["bootstrap_reps"]
    margin = PLAN.CFG["gates"]["coverage_delta_lower_ge"]                     # same margin as nominal
    out = {}
    for aid, cl in by.items():
        if aid == "B0":
            continue
        d = ST.bootstrap(cl, by["B0"], STRESS_METRICS, reps=reps,
                         seed=PLAN.CFG["inference"]["analysis_rng_seed"], kind="diff")
        row = {m: dict(delta=d[m]["point"], lower_one_sided_95=ST.lower_one_sided(d[m]),
                       upper_one_sided_95=ST.upper_one_sided(d[m]), ci95=ST.ci_two_sided(d[m]),
                       undefined_share=d[m]["undefined_share"]) for m in STRESS_METRICS}
        lb = [row[m]["lower_one_sided_95"] for m in ("coverage", "coverage_abrupt", "coverage_progressive")]
        row["flag_coverage_loss_beyond_margin"] = any(x is None or x < margin for x in lb)
        out[aid] = row
    return dict(role="descriptive stress; no gates; not confirmatory (P1b, EV2_DEVIATIONS D7)",
                margin_for_flag=margin, arms=out)


def stress_main():
    if not (RF.OUT / "FINAL_DONE_stress").exists():
        raise SystemExit("stress analysis refused: final stress campaign not completed")
    by = {}
    for f in sorted(RF.OUT.glob("stress_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for aid, cl in d["clusters"].items():
            by.setdefault(aid, []).extend(cl)
    res = stress_descriptive(by)
    (RF.OUT / "analysis_stress.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print(json.dumps({a: r["flag_coverage_loss_beyond_margin"] for a, r in res["arms"].items()}))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--stress", action="store_true")
    if ap.parse_args().stress:
        return stress_main()
    if not (RF.OUT / "FINAL_DONE_nominal").exists():
        raise SystemExit("analysis refused: final nominal campaign not completed")
    sel = json.loads((PLAN.EV2 / "outputs/dev/selection.json").read_text(encoding="utf-8"))
    by = {}
    for f in sorted(RF.OUT.glob("nominal_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for aid, cl in d["clusters"].items():
            by.setdefault(aid, []).extend(cl)
    prim = PLAN.CFG["primary_outcome"]; out = {"confirmatory": {}, "secondary": {}}
    for h, cid in sel["selected"].items():
        out["confirmatory"][h] = "no candidate" if not cid else GT.confirmatory(by[cid], by["B0"], prim[h])
    if sel["selected"].get("I4"):
        out["secondary"]["I4_minus_C_age"] = GT.evaluate(by[sel["selected"]["I4"]], by["C_age"], prim["I4"])
    for h, m in sel.get("random_control", {}).get("matched", {}).items():
        d = ST.bootstrap(by[m["candidate"]], by[m["random_arm"]], (prim[h], "executions_per_trip"),
                         reps=PLAN.CFG["inference"]["bootstrap_reps"],
                         seed=PLAN.CFG["inference"]["analysis_rng_seed"], kind="diff")
        out["secondary"][f"{h}_minus_matched_random"] = {
            k: dict(delta=d[k]["point"], ci95=ST.ci_two_sided(d[k]), upper_one_sided_95=ST.upper_one_sided(d[k]))
            for k in d}
    if "C" in by:
        out["secondary"]["C_minus_B0"] = {h: GT.evaluate(by["C"], by["B0"], prim[h]) for h, c in sel["selected"].items() if c}
    (RF.OUT / "analysis.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(json.dumps({h: (v if isinstance(v, str) else v["success"]) for h, v in out["confirmatory"].items()}))


if __name__ == "__main__":
    main()
