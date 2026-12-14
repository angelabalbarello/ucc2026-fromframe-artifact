"""EV2 — diagnostics allowed before registration (EV2_PROTOCOL.md §2):

  reproduce-ev1  (reanalysis, labelled) B0 instrumented vs the historical EV1 runner,
                 alert by alert, on EV1 development seeds 12001-12010, and cluster
                 counters vs ev1/outputs/search/search_log.jsonl (M108)
  frequency      B0 and the two cost/age CONTROLS (C_age, B0_maxskip2) on the EV2 development
                 seeds (14002-14011 after decision P6; the first run used 14001-14010):
                 metric frequencies, B0's own budget bound, benchmark and precision
                 projections. Intervention arms are NOT run here.
  aosc-validate  A-OSC-SC1 validation (AOSC_SC1_SPEC.md, decision P1) on the development
                 seeds, B0 ONLY: (i) amplitude 0 reproduces SC1 bit for bit; (ii) SC1
                 labels, onsets, intervals, dx and pre-onset observations are unchanged;
                 (iii) copy and alert frequencies of B0 rise relative to nominal.
                 Stress has no selection; intervention arms are NOT run here.

Outputs: ev2/outputs/diagnostics/<name>_<code_hash16>/ (never overwritten).
Usage: python -I ev2/src/diagnose.py reproduce-ev1|frequency|aosc-validate [--nproc 2]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as PLAN  # noqa: E402
import seeds as SEEDS  # noqa: E402

OUT = PLAN.EV2 / "outputs" / "diagnostics"
Z99, Z80 = 2.3263478740408408, 0.8416212335729143


def out_dir(name):
    d = OUT / f"{name}_{PLAN.code_hash()[:16]}"
    if d.exists() and any(d.iterdir()):
        raise SystemExit(f"{d} exists; diagnostics are never overwritten")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _repro(seed):
    import arms as A
    import evmetrics as M
    import stream as STR
    st = STR.stream(seed, mode="reanalysis")
    cat = PLAN.arms(); t0 = time.time()
    hist = A.FAM.run_m(st, cat["B0"]["cfg"]); b0 = A.run_m(st, cat["B0"])
    keys = ("alerts", "ev", "computed", "forced", "forced_not_otherwise")
    diff = [(r["persona"], r["trip"], r["slot"]) for r, h in zip(b0, hist) if any(r[k] != h[k] for k in keys)]
    import importlib.util
    spec = importlib.util.spec_from_file_location("ev1metrics", PLAN.ROOT / "ev1/src/metrics.py")
    em = importlib.util.module_from_spec(spec); spec.loader.exec_module(em)
    return dict(seed=seed, exogenous_hash=st["exogenous_hash"], episodes=len(b0), alert_diffs=len(diff),
                n_alerts=sum(len(r["alerts"]) for r in b0), ev1_clusters=em.clusters_of(hist, seed, st["n_trips"]),
                ev2_clusters=M.clusters_of(b0, seed, st["n_trips"], amax=3), runtime_s=round(time.time() - t0, 1))


def reproduce_ev1(nproc):
    od = out_dir("reproduce_ev1")
    seeds = list(range(12001, 12011))
    with Pool(nproc) as pool:
        res = list(pool.imap_unordered(_repro, seeds))
    log = {}
    for ln in (PLAN.ROOT / "ev1/outputs/search/search_log.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(ln)
        if d["cfg_id"] == "M108":
            log[d["seed"]] = d
    keys = ("n_alerts", "n_detected", "delay_sum", "n_stale", "n_dom_reused", "executions_per_episode",
            "forced_requests_per_trip")
    mism = []
    for r in res:
        h = {c["persona"]: c for c in log[r["seed"]]["clusters"]}
        if log[r["seed"]]["exogenous_hash"] != r["exogenous_hash"]:
            mism.append(dict(seed=r["seed"], reason="exogenous hash"))
        for c in r["ev1_clusters"]:
            bad = {k: (c[k], h[c["persona"]][k]) for k in keys if abs(c[k] - h[c["persona"]][k]) > 1e-9}
            if bad:
                mism.append(dict(seed=r["seed"], persona=c["persona"], diffs=bad))
    summary = dict(label="reanalysis of EV1 development seeds (historical, public); not EV2 development",
                   seeds=seeds, episodes=sum(r["episodes"] for r in res),
                   alerts=sum(r["n_alerts"] for r in res), b0_vs_ev1_runner_alert_diffs=sum(r["alert_diffs"] for r in res),
                   ev1_runner_vs_search_log_mismatches=mism, runtime_s=sum(r["runtime_s"] for r in res))
    (od / "result.json").write_text(json.dumps(dict(summary=summary, per_seed=res), indent=1, default=float), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=float))


def _freq(seed):
    import arms as A
    import evmetrics as M
    import stream as STR
    t0 = time.time(); st = STR.stream(seed, mode="dev"); tgen = time.time() - t0
    cat = PLAN.arms(); out = dict(seed=seed, gen_s=round(tgen, 1), runs={})
    for aid in ("B0", "C_age", "B0_maxskip2"):
        t1 = time.time(); recs = A.run_m(st, cat[aid])
        out["runs"][aid] = dict(runtime_s=round(time.time() - t1, 2),
                                clusters=M.clusters_of(recs, seed, st["n_trips"], amax=3))
    return out


def frequency(nproc):
    import evmetrics as M
    import stats as ST
    od = out_dir("frequency_dev")
    seeds = sorted(SEEDS.DEV)
    with Pool(nproc) as pool:
        res = sorted(pool.imap_unordered(_freq, seeds), key=lambda r: r["seed"])
    by = {a: [c for r in res for c in r["runs"][a]["clusters"]] for a in ("B0", "C_age", "B0_maxskip2")}
    pts = {a: M.point(c) for a, c in by.items()}
    rng = np.random.default_rng(PLAN.CFG["inference"]["analysis_rng_seed"])
    W = ST.weights(len(by["B0"]), 20000, rng)
    lvl = ST.bootstrap(by["B0"], None, ("alerts_per_trip", "sar12", "dsr2_raw", "dsr1_raw", "coverage"), kind="level", w=W)
    b0_load_ub = ST.upper_one_sided(lvl["alerts_per_trip"])
    prec = {}
    for name in ("sar12", "dsr2_raw"):
        se_lvl = float(np.nanstd(lvl[name]["reps"]))
        row = dict(b0_rate=pts["B0"][name], se_level_10seeds=se_lvl, contrasts={})
        for ctl in ("C_age", "B0_maxskip2"):
            d = ST.bootstrap(by[ctl], by["B0"], (name,), kind="diff", w=W)[name]
            se = float(np.nanstd(d["reps"]))
            row["contrasts"][ctl] = dict(delta=d["point"], se_10seeds=se,
                                         mde_one_sided_99_power80={n: (Z99 + Z80) * se * math.sqrt(10 / n)
                                                                   for n in (10, 20, 40, 60, 80)})
        # binomial lower bound on contrast SE if alerts were independent (optimistic):
        n_al = pts["B0"]["n_alerts"]
        row["n_alerts_10seeds"] = n_al
        prec[name] = row
    bench = dict(gen_s_per_seed=float(np.mean([r["gen_s"] for r in res])),
                 run_s_per_arm_seed={a: float(np.mean([r["runs"][a]["runtime_s"] for r in res])) for a in by})
    n_arms_search = 2 + 14 + 2 + len(PLAN.CFG["random_force_prob_grid"])      # B0,C_age,I*,controls,RF
    bench["search_cpu_s_estimate_10_dev_seeds"] = 10 * (bench["gen_s_per_seed"] + n_arms_search * bench["run_s_per_arm_seed"]["B0"])
    summary = dict(label="EV2 development seeds; B0 and controls only (no intervention arms)", seeds=seeds,
                   points={a: {k: pts[a][k] for k in ("alerts_per_trip", "coverage", "coverage_abrupt",
                                                     "coverage_progressive", "tta_ef", "delay_detected_s", "sar12",
                                                     "dsr2_raw", "dsr1_raw", "dsr2_raw_newest", "dom_reused_frac",
                                                     "tie_top3_frac", "short_window_frac", "executions_per_trip",
                                                     "hist_force_requests_per_trip", "off_required_per_trip",
                                                     "amax_exhausted_trip_frac", "n_alerts")} for a in pts},
                   b0_load_upper_one_sided_95=b0_load_ub, b0_meets_own_budget_gate=b0_load_ub is not None and b0_load_ub <= 2.5,
                   precision=prec, benchmark=bench)
    (od / "result.json").write_text(json.dumps(dict(summary=summary, per_seed=res), indent=1, default=float), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=float))


AOSC_KEYS = ("alerts_per_trip", "off_required_per_trip", "coverage", "coverage_abrupt",
             "coverage_progressive", "tta_ef", "sar12", "dsr2_raw", "dsr1_raw", "dom_reused_frac",
             "executions_per_trip", "hist_force_requests_per_trip", "amax_exhausted_trip_frac", "n_alerts")


def _aosc(seed):
    import aosc_sc1 as AO
    import arms as A
    import evmetrics as M
    import stream as STR
    t0 = time.time()
    nom = STR.stream(seed, mode="dev", scenario="nominal")
    stx = STR.stream(seed, mode="dev", scenario="aosc_sc1")
    a0 = AO.generate_seed_aosc(seed, amp=0.0, keep=False)          # guard already passed above
    gen_s = time.time() - t0
    same_contract = True; pre_onset_equal = True; n_ep = n_changed = 0
    for (_, _, en), (_, _, es) in zip(nom["trips"], stx["trips"]):
        for a, b in zip(en, es):
            n_ep += 1
            same_contract &= ((a.recipe, a.cat, a.requires, a.onset, a.match_start, a.match_end,
                               a.response_draw) == (b.recipe, b.cat, b.requires, b.onset, b.match_start,
                                                    b.match_end, b.response_draw)
                              and np.array_equal(a.dx, b.dx))
            if a.requires:
                pre_onset_equal &= bool(np.array_equal(a.p_obs[:a.onset], b.p_obs[:b.onset]))
            n_changed += int(not np.array_equal(a.p_obs, b.p_obs))
    cat = PLAN.arms(); runs = {}
    for scen, st in (("nominal", nom), ("aosc_sc1", stx)):
        runs[scen] = M.clusters_of(A.run_m(st, cat["B0"]), seed, st["n_trips"], amax=3)
    return dict(seed=seed, gen_s=round(gen_s, 1),
                amp0_identical=(a0.exogenous_hash == nom["exogenous_hash"]),
                same_contract=bool(same_contract), pre_onset_equal=bool(pre_onset_equal),
                episodes=n_ep, episodes_with_changed_obs=n_changed, runs=runs)


def aosc_validate(nproc):
    import evmetrics as M
    import stats as ST
    import stream as STR
    od = out_dir("aosc_validate_dev")
    seeds = sorted(SEEDS.DEV)
    with Pool(nproc) as pool:
        res = sorted(pool.imap_unordered(_aosc, seeds), key=lambda r: r["seed"])
    by = {sc: [c for r in res for c in r["runs"][sc]] for sc in ("nominal", "aosc_sc1")}
    pts = {sc: {k: M.point(c)[k] for k in AOSC_KEYS} for sc, c in by.items()}
    rng = np.random.default_rng(PLAN.CFG["inference"]["analysis_rng_seed"])
    W = ST.weights(len(by["nominal"]), 20000, rng)
    keys = ("alerts_per_trip", "off_required_per_trip", "sar12", "dsr2_raw", "dom_reused_frac", "coverage")
    d = ST.bootstrap(by["aosc_sc1"], by["nominal"], keys, kind="diff", w=W)
    diffs = {k: dict(delta=d[k]["point"], lower_one_sided_95=ST.lower_one_sided(d[k]),
                     upper_one_sided_95=ST.upper_one_sided(d[k])) for k in keys}
    checks = dict(i_amp0_bit_identical_all_seeds=all(r["amp0_identical"] for r in res),
                  ii_sc1_contract_unchanged_all_seeds=all(r["same_contract"] and r["pre_onset_equal"] for r in res),
                  iii_alerts_rise=diffs["alerts_per_trip"]["lower_one_sided_95"] > 0,
                  iii_copies_rise_sar12=diffs["sar12"]["lower_one_sided_95"] > 0,
                  iii_copies_rise_dom_reused=diffs["dom_reused_frac"]["lower_one_sided_95"] > 0)
    summary = dict(label="A-OSC-SC1 validation on EV2 development seeds; B0 only; stress has no selection",
                   seeds=seeds, params=STR.aosc_params(), generator_hash=STR.generator_hash("aosc_sc1"),
                   checks=checks, points=pts, stress_minus_nominal=diffs,
                   episodes_with_changed_obs_frac=sum(r["episodes_with_changed_obs"] for r in res) / sum(r["episodes"] for r in res))
    (od / "result.json").write_text(json.dumps(dict(summary=summary, per_seed=res), indent=1, default=float), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=float))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("what", choices=("reproduce-ev1", "frequency", "aosc-validate"))
    ap.add_argument("--nproc", type=int, default=2); a = ap.parse_args()
    {"reproduce-ev1": reproduce_ev1, "frequency": frequency, "aosc-validate": aosc_validate}[a.what](a.nproc)


if __name__ == "__main__":
    main()
