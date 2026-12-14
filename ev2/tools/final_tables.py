"""EV2 — descriptive tables of the final campaigns (points per arm; B0's own load bound;
seed-level bootstrap sensitivity of the confirmatory contrasts, P5: reported, not a gate).
Reads outputs/final/*.json; writes outputs/final/tables.json. Reporting only.
Usage: python -I ev2/tools/final_tables.py
"""
import json
import sys
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import evmetrics as MET  # noqa: E402
import plan as PLAN  # noqa: E402
import stats as ST  # noqa: E402

OUT = PLAN.EV2 / "outputs" / "final"
KEYS = ("alerts_per_trip", "coverage", "coverage_abrupt", "coverage_progressive", "tta_ef", "delay_detected_s",
        "sar12", "dsr2_raw", "dsr1_raw", "dom_reused_frac", "executions_per_trip", "off_required_per_trip",
        "amax_exhausted_trip_frac", "n_alerts")


def load(which):
    by = {}
    for f in sorted(OUT.glob(f"{which}_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for aid, cl in d["clusters"].items():
            by.setdefault(aid, []).extend(cl)
    return by


def main():
    sel = json.loads((PLAN.EV2 / "outputs/dev/selection.json").read_text(encoding="utf-8"))
    prim = PLAN.CFG["primary_outcome"]
    res = {}
    for which in ("nominal", "stress"):
        by = load(which)
        res[which] = dict(points={a: {k: MET.point(c)[k] for k in KEYS} for a, c in by.items()})
        lvl = ST.bootstrap(by["B0"], None, ("alerts_per_trip",), kind="level")["alerts_per_trip"]
        res[which]["b0_load_upper_one_sided_95"] = ST.upper_one_sided(lvl)
    by = load("nominal")
    sens = {}
    for h, cid in sel["selected"].items():
        if not cid:
            continue
        m = prim[h]
        r = ST.bootstrap_by_seed(by[cid], by["B0"], (m,))
        lv = ST.bootstrap_by_seed(by[cid], None, ("alerts_per_trip",), kind="level")["alerts_per_trip"]
        sens[h] = dict(config=cid, primary=m, point=r[m]["point"],
                       upper_one_sided_99=ST.upper_one_sided(r[m], 0.99), ci95=ST.ci_two_sided(r[m]),
                       load_upper_one_sided_95=ST.upper_one_sided(lv))
    res["seed_level_sensitivity_nominal"] = sens
    (OUT / "tables.json").write_text(json.dumps(res, indent=1, default=float), encoding="utf-8")
    print(json.dumps(dict(b0_load=[res[w]["b0_load_upper_one_sided_95"] for w in ("nominal", "stress")],
                          sens=sens), indent=1, default=float))


if __name__ == "__main__":
    main()
