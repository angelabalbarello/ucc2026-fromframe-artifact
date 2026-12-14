"""EV2 — selection in development (EV2_PROTOCOL.md §5). Reads ev2/outputs/dev/dev_log.jsonl.

For each hypothesis H1-H5: evaluate every grid point against B0 with the gates; choose the
smallest primary outcome among admissible points (ties: executions, TTA_ef, cfg_id).
Every row is kept with its rejection reasons. Writes selection.json/.md and, when two or
more interventions are selected, the combination C (which must then be run on development
with run_dev.py --arms C and re-checked with `select.py --check-combination`).
Refuses to run unless every arm of the catalogue has all development seeds.

`--calibrate-random` (decision P4, after selection): for each selected I4/I5 candidate,
picks the random causal forcing arm RF_k whose development executions/trip is closest to
the candidate's (ties: smaller probability) and records the matching error. The matched RF
arm runs in the final campaigns as the "where vs how much" control (secondary contrast).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates as GT  # noqa: E402
import evmetrics as MET  # noqa: E402
import plan as PLAN  # noqa: E402
import run_dev as RD  # noqa: E402
import seeds as SEEDS  # noqa: E402


def clusters_by_arm(required):
    done = RD.load_log(); code_h = PLAN.code_hash(); by = {}
    for aid in required:
        rows = [done.get((aid, s)) for s in sorted(SEEDS.DEV)]
        if any(r is None for r in rows):
            raise SystemExit(f"arm {aid} lacks development seeds; run run_dev.py first")
        if any(r["code_hash"] != code_h for r in rows):
            raise SystemExit(f"arm {aid} was run with another code version")
        by[aid] = [c for r in rows for c in r["clusters"]]
    return by


def match_random(exec_cand, rf_exec):
    """rf_exec: {rf_id: (prob, executions/trip)} -> (rf_id, relative error)."""
    rid = min(rf_exec, key=lambda k: (abs(rf_exec[k][1] - exec_cand), rf_exec[k][0]))
    return rid, (rf_exec[rid][1] - exec_cand) / exec_cand


def calibrate_random(sel, cat):
    rfs = [k for k, v in cat.items() if v["role"] == "calibration"]
    targets = {h: c for h, c in sel["selected"].items() if c and h in ("I4", "I5")}
    by = clusters_by_arm(rfs + list(targets.values()))
    rf_exec = {k: (cat[k]["params"]["prob"], MET.point(by[k])["executions_per_trip"]) for k in rfs}
    out = {}
    for h, cid in targets.items():
        ex = MET.point(by[cid])["executions_per_trip"]
        rid, err = match_random(ex, rf_exec)
        out[h] = dict(candidate=cid, executions_per_trip_candidate=ex, random_arm=rid,
                      prob=rf_exec[rid][0], executions_per_trip_random=rf_exec[rid][1],
                      relative_matching_error=err)
    return dict(rule="closest development executions/trip; ties -> smaller probability (P4)",
                grid={k: dict(prob=p, executions_per_trip=e) for k, (p, e) in rf_exec.items()},
                matched=out, note="no I4/I5 selected -> no random control" if not out else "")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--check-combination", action="store_true")
    ap.add_argument("--calibrate-random", action="store_true")
    ap.add_argument("--reps", type=int, default=20000)
    a = ap.parse_args()
    cat = PLAN.arms(); prim = PLAN.CFG["primary_outcome"]
    inter = [k for k, v in cat.items() if v["role"] in prim]
    out_f = RD.OUT / "selection.json"
    if a.calibrate_random:
        sel = json.loads(out_f.read_text(encoding="utf-8"))
        sel["random_control"] = calibrate_random(sel, cat)
        out_f.write_text(json.dumps(sel, indent=1, default=float), encoding="utf-8")
        print(json.dumps(sel["random_control"], indent=1, default=float)); return
    if a.check_combination:
        sel = json.loads(out_f.read_text(encoding="utf-8"))
        by = clusters_by_arm(["B0", "C"])
        res = {h: GT.evaluate(by["C"], by["B0"], prim[h], a.reps) for h in sel["selected"] if sel["selected"][h]}
        sel["combination_dev"] = dict(results=res, admissible=all(r["admissible"] for r in res.values()),
                                      verdict="combination admissible in development" if all(r["admissible"] for r in res.values())
                                      else "combinação inviável (registered; no subset search)")
        out_f.write_text(json.dumps(sel, indent=1, default=float), encoding="utf-8"); print(sel["combination_dev"]["verdict"]); return
    by = clusters_by_arm(["B0"] + inter)
    rows, chosen = [], {}
    for h in sorted(prim):
        hr = []
        for aid in [k for k in inter if cat[k]["role"] == h]:
            ev = GT.evaluate(by[aid], by["B0"], prim[h], a.reps)
            pt = MET.point(by[aid])
            hr.append(dict(hypothesis=h, cfg_id=aid, params=cat[aid].get("params"), admissible=ev["admissible"],
                           failed=ev["failed"], primary=prim[h], primary_point=pt[prim[h]],
                           primary_delta=ev["checks"]["G-prim"]["point"], executions_per_trip=pt["executions_per_trip"],
                           tta_ef=pt["tta_ef"], checks=ev["checks"]))
        s = GT.select(hr)
        chosen[h] = s["cfg_id"] if s else None
        rows += hr
    selected_specs = {h: ({**cat[c]["params"]} if c else None) for h, c in chosen.items()}
    comb = GT.combine(selected_specs)
    out = dict(code_hash=PLAN.code_hash(), b0=PLAN.b0_cfg(), selected=chosen, rows=rows, combination=comb,
               note="hypothesis without candidate stays 'no candidate'; rules are not relaxed")
    RD.OUT.mkdir(parents=True, exist_ok=True)
    out_f.write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    md = ["# EV2 — seleção em desenvolvimento", "", "| H | Config | Parâmetros | Admissível | Falhas | Primário | Delta |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['hypothesis']} | {r['cfg_id']} | {r['params']} | {'sim' if r['admissible'] else 'não'} | "
                  f"{', '.join(r['failed']) or '—'} | {r['primary_point']} | {r['primary_delta']} |")
    md += ["", "Selecionadas: " + json.dumps(chosen), "", "Combinação: " + json.dumps(comb)]
    (RD.OUT / "selection.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
