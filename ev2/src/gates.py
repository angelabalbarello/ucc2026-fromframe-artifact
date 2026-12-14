"""EV2 — development gates, selection, combination and the confirmatory decision rule.

Gates (all required; EV2_PROTOCOL.md §5), each against B0 on the same clusters:
  G-load  one-sided 95% upper bound of alerts/trip of the arm            <= 2.5
  G-cov   one-sided 95% lower bound of delta coverage (all, abrupt, prog) >= -0.02
  G-tta   one-sided 95% upper bound of delta TTA_ef (all, abrupt, prog)   <  +1.0 s
  G-off   one-sided 95% upper bound of delta off-required alerts/trip     <= +0.05
  G-cost  one-sided 95% upper bound of executions ratio arm/B0            <= 1.10
  G-prim  strict point improvement of the hypothesis' primary outcome (delta < 0)
A gate whose bound is NA (too many undefined replicates) FAILS. No outcome is swapped.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

import stats as ST

CFG = json.loads((Path(__file__).resolve().parents[1] / "config" / "ev2_config.json").read_text(encoding="utf-8"))
G = CFG["gates"]
REG = {"all": "", "abrupt": "_abrupt", "progressive": "_progressive"}


def evaluate(arm_clusters, b0_clusters, primary, reps=20000, seed=None):
    seed = CFG["inference"]["analysis_rng_seed"] if seed is None else seed
    a, b = ST.align(arm_clusters, b0_clusters)
    rng = np.random.default_rng(seed)
    W = ST.weights(len(a), reps, rng)
    lvl = ST.bootstrap(a, None, ("alerts_per_trip",), kind="level", w=W)
    dif = ST.bootstrap(a, b, tuple(f"coverage{REG[r]}" for r in REG) +
                       tuple(f"tta_ef{REG[r]}" for r in REG) + ("off_required_per_trip", primary), kind="diff", w=W)
    rat = ST.bootstrap(a, b, ("executions_per_trip",), kind="ratio", w=W)
    out = dict(primary=primary, n_clusters=len(a), checks={})
    ub = ST.upper_one_sided(lvl["alerts_per_trip"])
    out["checks"]["G-load"] = dict(bound=ub, point=lvl["alerts_per_trip"]["point"],
                                   ok=ub is not None and ub <= G["load_upper_le"])
    for r, suf in REG.items():
        lb = ST.lower_one_sided(dif[f"coverage{suf}"])
        out["checks"][f"G-cov-{r}"] = dict(bound=lb, point=dif[f"coverage{suf}"]["point"],
                                          ok=lb is not None and lb >= G["coverage_delta_lower_ge"])
        u = ST.upper_one_sided(dif[f"tta_ef{suf}"])
        out["checks"][f"G-tta-{r}"] = dict(bound=u, point=dif[f"tta_ef{suf}"]["point"],
                                          ok=u is not None and u < G["tta_ef_delta_upper_lt"])
    u = ST.upper_one_sided(dif["off_required_per_trip"])
    out["checks"]["G-off"] = dict(bound=u, point=dif["off_required_per_trip"]["point"],
                                  ok=u is not None and u <= G["off_required_delta_upper_le"])
    u = ST.upper_one_sided(rat["executions_per_trip"])
    out["checks"]["G-cost"] = dict(bound=u, point=rat["executions_per_trip"]["point"],
                                   ok=u is not None and u <= G["exec_ratio_upper_le"])
    p = dif[primary]["point"]
    out["checks"]["G-prim"] = dict(point=p, ok=p is not None and p < 0)
    out["admissible"] = all(c["ok"] for c in out["checks"].values())
    out["failed"] = [k for k, c in out["checks"].items() if not c["ok"]]
    return out


def select(rows, tol=None):
    """rows: dicts with cfg_id, admissible, primary_point, executions_per_trip, tta_ef.
    Smallest primary among admissible; ties (<= tol): fewer executions, lower TTA_ef, cfg_id."""
    tol = CFG["tie_tolerance"] if tol is None else tol
    adm = [r for r in rows if r["admissible"]]
    if not adm:
        return None
    best = min(r["primary_point"] for r in adm)
    tied = [r for r in adm if r["primary_point"] - best <= tol]
    tied.sort(key=lambda r: (r["executions_per_trip"], r["tta_ef"], r["cfg_id"]))
    return tied[0]


def combine(selected):
    """Combination C from the interventions selected in development (dict H -> hooks/mheg).
    Order: I5 (MHEG) before scheduling; I3 risk transform; I1 freshness buffer; I2 weighting
    (if combined with I1, weights the I1 buffer - explicit interaction, see EV2_DEVIATIONS);
    I4 uses the raw top-3 and shares the single pending request. Returns None with <2."""
    if len([h for h, v in selected.items() if v]) < 2:
        return None
    hooks, mheg = {}, {"kind": "counting"}
    for h, v in selected.items():
        if not v:
            continue
        if h == "I5":
            mheg = {"kind": "risk_skip", **v}
        else:
            hooks.update(v)
    return dict(eaml=hooks, mheg=mheg)


def confirmatory(arm_clusters, b0_clusters, primary, reps=20000, seed=None):
    """Test-campaign rule: one-sided 99% upper bound (Bonferroni over H1-H5) of
    delta primary < 0 AND all gates on the test set."""
    seed = CFG["inference"]["analysis_rng_seed"] if seed is None else seed
    g = evaluate(arm_clusters, b0_clusters, primary, reps, seed)
    d = ST.bootstrap(arm_clusters, b0_clusters, (primary,), reps=reps, seed=seed + 1)[primary]
    ub99 = ST.upper_one_sided(d, 0.99)
    return dict(gates=g, primary_upper_99=ub99, primary_point=d["point"],
                ci95=ST.ci_two_sided(d), success=bool(g["admissible"] and ub99 is not None and ub99 < 0))
