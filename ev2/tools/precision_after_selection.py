"""EV2 — sample-size re-evaluation with the REAL development contrasts of the selected
configurations (P2 condition: repeat the precision estimate after the development search
and before the freeze). Development seeds only; reads outputs/dev/dev_log.jsonl and
selection.json. Writes outputs/dev/precision_<code_hash16>/result.json (never overwritten).
Not part of the frozen decision code (tools/ is outside the code hash): it only reports.
Usage: python -I ev2/tools/precision_after_selection.py
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import evmetrics as MET  # noqa: E402
import plan as PLAN  # noqa: E402
import stats as ST  # noqa: E402
spec = importlib.util.spec_from_file_location("ev2_select", SRC / "select.py")
SEL = importlib.util.module_from_spec(spec); spec.loader.exec_module(SEL)

Z99, Z80, Z95 = 2.3263478740408408, 0.8416212335729143, 1.6448536269514722


def main():
    sel = json.loads((PLAN.EV2 / "outputs/dev/selection.json").read_text(encoding="utf-8"))
    prim = PLAN.CFG["primary_outcome"]
    od = PLAN.EV2 / "outputs" / "dev" / f"precision_{PLAN.code_hash()[:16]}"
    if od.exists() and any(od.iterdir()):
        raise SystemExit(f"{od} exists; never overwritten")
    od.mkdir(parents=True, exist_ok=True)
    ids = ["B0"] + [c for c in sel["selected"].values() if c] + (["C"] if "combination_dev" in sel else [])
    ids += sorted({m["random_arm"] for m in sel.get("random_control", {}).get("matched", {}).values()})
    by = SEL.clusters_by_arm(ids)
    rng = np.random.default_rng(PLAN.CFG["inference"]["analysis_rng_seed"])
    W = ST.weights(len(by["B0"]), 20000, rng)
    rows = {}
    for h, cid in sel["selected"].items():
        if not cid:
            continue
        m = prim[h]
        d = ST.bootstrap(by[cid], by["B0"], (m,), kind="diff", w=W)[m]
        se = float(np.nanstd(d["reps"])); b0 = MET.point(by["B0"])[m]
        rows[h] = dict(config=cid, primary=m, b0=b0, delta_dev=d["point"], se_10seeds=se,
                       z_dev=(d["point"] / se if se > 0 else None),
                       mde_99_power80={n: (Z99 + Z80) * se * math.sqrt(10 / n) for n in (20, 40)},
                       power_at_observed_delta_20={},
                       ub99_projected_20=d["point"] + Z99 * se * math.sqrt(10 / 20))
        for n in (20, 40):
            se_n = se * math.sqrt(10 / n)
            # one-sided 99% test, power if the true effect equals half / the full dev effect
            for frac in (0.5, 1.0):
                eff = abs(d["point"]) * frac
                pw = 0.5 * (1 + math.erf((eff / se_n - Z99) / math.sqrt(2))) if se_n > 0 else None
                rows[h]["power_at_observed_delta_20"][f"n{n}_eff{frac}"] = pw
    rnd = {}
    for h, mt in sel.get("random_control", {}).get("matched", {}).items():
        m = prim[h]
        d = ST.bootstrap(by[mt["candidate"]], by[mt["random_arm"]], (m,), kind="diff", w=W)[m]
        rnd[h] = dict(candidate=mt["candidate"], random=mt["random_arm"], primary=m, delta_dev=d["point"],
                      ci95=ST.ci_two_sided(d))
    out = dict(label="development seeds 14002-14011; selected configs vs B0; projection by SE ~ 1/sqrt(seeds)",
               code_hash=PLAN.code_hash(), contrasts=rows, candidate_minus_matched_random_dev=rnd)
    (od / "result.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
