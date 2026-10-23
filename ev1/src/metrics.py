"""EV1 — métricas por cluster (persona × semente) e agregação. Definições: EV1_PROTOCOL.md §4."""
from __future__ import annotations

import math
from collections import defaultdict

import numpy as np

DT = 10.0 / 96
SAR_STALE = 0.60
Z90 = 1.645
Z95 = 1.96


def cluster_metrics(recs, n_trips):
    """recs: registros de UM cluster (uma persona numa semente), qualquer família."""
    det = {"all": [], "abrupt": [], "progressive": []}
    delays = []
    off = defaultdict(int)
    rep = red = n_al = stale = dom_reused = 0
    dom_age = []
    for r in recs:
        n_al += len(r["alerts"])
        for (rd, dr, age, s12) in r["ev"]:
            red += rd; dom_reused += dr; dom_age.append(age); stale += int(s12 > SAR_STALE)
        if r["requires"]:
            inside = [t for t in r["alerts"] if r["match_start"] <= t < r["match_end"]]
            off["C_pre"] += sum(1 for t in r["alerts"] if t < r["match_start"])
            hit = bool(inside)
            det["all"].append(hit); det["progressive" if r["progressive"] else "abrupt"].append(hit)
            if hit:
                delays.append((inside[0] - r["onset"]) * DT); rep += len(inside) - 1
        else:
            off[r["cat"]] += len(r["alerts"])
    comp = sum(r["computed"] for r in recs)
    mean = lambda x: float(np.mean(x)) if x else None  # noqa: E731
    return dict(
        coverage=mean(det["all"]), coverage_abrupt=mean(det["abrupt"]),
        coverage_progressive=mean(det["progressive"]),
        n_required=len(det["all"]), n_detected=len(delays),
        delay_s=mean(delays), delay_sum=float(sum(delays)),
        alerts_per_trip=n_al / n_trips, n_alerts=n_al,
        off_required_per_trip=sum(off.values()) / n_trips,
        off_normal_per_trip=off["Normal"] / n_trips, off_attention_per_trip=off["Atenção"] / n_trips,
        off_borderline_per_trip=off["Limítrofe"] / n_trips,
        off_critical_preonset_per_trip=off["C_pre"] / n_trips,
        repeats_in_required_per_trip=rep / n_trips, redundant_class_per_trip=red / n_trips,
        n_stale=stale, n_dom_reused=dom_reused,
        dom_age_p90=float(np.percentile(dom_age, 90)) if dom_age else None,
        executions_per_episode=comp / len(recs),
        forced_requests_per_trip=sum(r["forced"] for r in recs) / n_trips,
        forced_not_otherwise_per_trip=sum(r["forced_not_otherwise"] for r in recs) / n_trips)


def clusters_of(recs, seed, n_trips):
    by = defaultdict(list)
    for r in recs:
        by[r["persona"]].append(r)
    out = []
    for persona, rs in by.items():
        m = cluster_metrics(rs, n_trips); m.update(persona=persona, seed=seed); out.append(m)
    return out


def summarize(clusters):
    """Média por cluster; U90 da carga; SAR e fração de valor dominante reutilizado
    agregados por alerta (total de alertas no conjunto)."""
    def mean_ci(f):
        v = [c[f] for c in clusters if c[f] is not None]
        if not v:
            return None, None, None
        m = float(np.mean(v)); se = float(np.std(v, ddof=1) / math.sqrt(len(v))) if len(v) > 1 else 0.0
        return m, se, len(v)
    out = {}
    for f in ("coverage", "coverage_abrupt", "coverage_progressive", "delay_s", "alerts_per_trip",
              "off_required_per_trip", "off_normal_per_trip", "off_attention_per_trip",
              "off_borderline_per_trip", "off_critical_preonset_per_trip",
              "repeats_in_required_per_trip", "redundant_class_per_trip",
              "executions_per_episode", "forced_requests_per_trip", "forced_not_otherwise_per_trip"):
        m, se, n = mean_ci(f)
        out[f] = m
        if m is not None:
            out[f + "_ci95"] = [m - Z95 * se, m + Z95 * se]
    m, se, _ = mean_ci("alerts_per_trip")
    out["alerts_per_trip_u90"] = m + Z90 * se
    na = sum(c["n_alerts"] for c in clusters)
    out["sar"] = sum(c["n_stale"] for c in clusters) / na if na else 0.0
    out["dominant_reused_frac"] = sum(c["n_dom_reused"] for c in clusters) / na if na else 0.0
    out["n_alerts"] = na; out["n_clusters"] = len(clusters)
    out["n_required"] = sum(c["n_required"] for c in clusters)
    out["n_detected"] = sum(c["n_detected"] for c in clusters)
    return out


def paired(ca, cb, f):
    rb = {(c["persona"], c["seed"]): c for c in cb}
    d = [c[f] - rb[(c["persona"], c["seed"])][f] for c in ca
         if c[f] is not None and rb[(c["persona"], c["seed"])][f] is not None]
    if len(d) < 2:
        return None
    m = float(np.mean(d)); se = float(np.std(d, ddof=1) / math.sqrt(len(d)))
    return dict(n=len(d), mean=m, ci95=[m - Z95 * se, m + Z95 * se])
