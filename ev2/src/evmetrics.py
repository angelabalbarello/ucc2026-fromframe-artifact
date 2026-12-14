"""EV2 — per-cluster counters and aggregate statistics (EV2_PROTOCOL.md §3).

Counters are kept per cluster (persona x seed) so that every rate can be recomputed as a
ratio of sums inside a cluster bootstrap. Rates with a zero denominator are NA (None),
never zero. EV1-compatible fields are computed with the same rules as ev1/src/metrics.py.
"""
from __future__ import annotations

from collections import defaultdict

DT = 10.0 / 96
T = 96
STALE = 0.60
MISS_PENALTY_S = 10.0

COUNTERS = (
    "n_trips", "n_episodes", "n_required", "n_detected", "n_req_abrupt", "n_det_abrupt",
    "n_req_prog", "n_det_prog", "delay_sum", "tta_sum", "tta_sum_abrupt", "tta_sum_prog",
    "n_alerts", "n_off_required", "n_off_normal", "n_off_attention", "n_off_borderline",
    "n_off_preonset", "n_stale12", "n_dom_reused", "n_audited", "n_dsr2_raw", "n_dsr1_raw",
    "n_dsr2_eff", "n_dsr1_eff", "n_dsr2_raw_newest", "n_short_window", "n_tie_top3",
    "n_first", "n_first_stale12", "n_first_dsr2", "n_realert", "n_realert_stale12", "n_realert_dsr2",
    "n_executions", "n_hist_force_requests", "n_forced_not_otherwise", "n_i4_requests",
    "n_i4_served", "n_i4_unserved_boundary", "n_i4_holds", "n_random_requests",
    "n_hold_quality", "n_hold_guard", "n_amax_exhausted_trips", "sum_sources_top3",
)


def episode_tta(r):
    inside = [t for t in r["alerts"] if r["match_start"] <= t < r["match_end"]]
    if inside:
        return (inside[0] - r["onset"]) * DT, True, inside
    return (T - r["onset"]) * DT + MISS_PENALTY_S, False, inside


def cluster_counters(recs, n_trips, amax=None):
    c = defaultdict(float)
    c["n_trips"] = n_trips; c["n_episodes"] = len(recs)
    trips_alerts = defaultdict(int)
    for r in recs:
        c["n_alerts"] += len(r["alerts"]); c["n_executions"] += r["computed"]
        c["n_forced_not_otherwise"] += r.get("forced_not_otherwise", 0)
        trips_alerts[r["trip"]] += len(r["alerts"])
        for (rd, dr, age, s12) in r["ev"]:
            c["n_stale12"] += int(s12 > STALE); c["n_dom_reused"] += dr
        if r["requires"]:
            tta, hit, inside = episode_tta(r)
            reg = "prog" if r["progressive"] else "abrupt"
            c["n_required"] += 1; c[f"n_req_{reg}"] += 1; c["tta_sum"] += tta; c[f"tta_sum_{reg}"] += tta
            c["n_off_preonset"] += sum(1 for t in r["alerts"] if t < r["match_start"])
            if hit:
                c["n_detected"] += 1; c[f"n_det_{reg}"] += 1; c["delay_sum"] += (inside[0] - r["onset"]) * DT
        else:
            key = {"Normal": "n_off_normal", "Atenção": "n_off_attention", "Limítrofe": "n_off_borderline"}.get(r["cat"])
            if key:
                c[key] += len(r["alerts"])
        e = r.get("ev2")
        if e:
            for a in e["audit"]:
                c["n_audited"] += 1
                for k in ("dsr2_raw", "dsr1_raw", "dsr2_eff", "dsr1_eff", "dsr2_raw_newest"):
                    c["n_" + k] += a[k]
                c["n_short_window"] += int(a["short_window"]); c["n_tie_top3"] += a["tie_top3"]
                c["sum_sources_top3"] += a["n_sources_top3"]
                s = int(a["rho12"] > STALE)
                if a["first_in_episode"]:
                    c["n_first"] += 1; c["n_first_stale12"] += s; c["n_first_dsr2"] += a["dsr2_raw"]
                else:
                    c["n_realert"] += 1; c["n_realert_stale12"] += s; c["n_realert_dsr2"] += a["dsr2_raw"]
            c["n_hist_force_requests"] += e["hist_force_requests"]; c["n_i4_requests"] += e["i4_requests"]
            c["n_i4_served"] += e["i4_served"]; c["n_i4_unserved_boundary"] += e["i4_unserved_boundary"]
            c["n_i4_holds"] += e["i4_holds"]; c["n_random_requests"] += e["random_requests"]
            c["n_hold_quality"] += e["holds"].get("evidence_quality", 0)
            c["n_hold_guard"] += e["holds"].get("event_guard", 0)
        else:
            c["n_hist_force_requests"] += r.get("forced", 0)
    c["n_off_required"] = c["n_off_normal"] + c["n_off_attention"] + c["n_off_borderline"] + c["n_off_preonset"]
    if amax is not None:
        c["n_amax_exhausted_trips"] = sum(1 for v in trips_alerts.values() if v >= amax)
    return {k: float(c.get(k, 0.0)) for k in COUNTERS}


def clusters_of(recs, seed, n_trips, amax=None):
    by = defaultdict(list)
    for r in recs:
        by[r["persona"]].append(r)
    return [dict(persona=p, seed=seed, **cluster_counters(rs, n_trips, amax)) for p, rs in sorted(by.items())]


def _ratio(num, den):
    return num / den if den else None


# statistic name -> (numerator counter, denominator counter): every statistic is a ratio of sums
RATIOS = {
    "sar12": ("n_stale12", "n_alerts"),
    "dsr2_raw": ("n_dsr2_raw", "n_audited"),
    "dsr1_raw": ("n_dsr1_raw", "n_audited"),
    "dsr2_eff": ("n_dsr2_eff", "n_audited"),
    "dsr1_eff": ("n_dsr1_eff", "n_audited"),
    "dsr2_raw_newest": ("n_dsr2_raw_newest", "n_audited"),
    "dom_reused_frac": ("n_dom_reused", "n_alerts"),
    "coverage": ("n_detected", "n_required"),
    "coverage_abrupt": ("n_det_abrupt", "n_req_abrupt"),
    "coverage_progressive": ("n_det_prog", "n_req_prog"),
    "delay_detected_s": ("delay_sum", "n_detected"),
    "tta_ef": ("tta_sum", "n_required"),
    "tta_ef_abrupt": ("tta_sum_abrupt", "n_req_abrupt"),
    "tta_ef_progressive": ("tta_sum_prog", "n_req_prog"),
    "alerts_per_trip": ("n_alerts", "n_trips"),
    "off_required_per_trip": ("n_off_required", "n_trips"),
    "executions_per_trip": ("n_executions", "n_trips"),
    "executions_per_episode": ("n_executions", "n_episodes"),
    "stale12_alerts_per_trip": ("n_stale12", "n_trips"),
    "dsr2_alerts_per_trip": ("n_dsr2_raw", "n_trips"),
    "sar12_first": ("n_first_stale12", "n_first"),
    "sar12_realert": ("n_realert_stale12", "n_realert"),
    "dsr2_first": ("n_first_dsr2", "n_first"),
    "dsr2_realert": ("n_realert_dsr2", "n_realert"),
    "tie_top3_frac": ("n_tie_top3", "n_audited"),
    "short_window_frac": ("n_short_window", "n_audited"),
    "hist_force_requests_per_trip": ("n_hist_force_requests", "n_trips"),
    "i4_requests_per_trip": ("n_i4_requests", "n_trips"),
    "random_requests_per_trip": ("n_random_requests", "n_trips"),
    "amax_exhausted_trip_frac": ("n_amax_exhausted_trips", "n_trips"),
}
STATS = {n: (lambda s, x=x, y=y: _ratio(s[x], s[y])) for n, (x, y) in RATIOS.items()}


def summed(clusters):
    out = defaultdict(float)
    for c in clusters:
        for k in COUNTERS:
            out[k] += c[k]
    return dict(out)


def point(clusters):
    s = summed(clusters)
    return {k: f(s) for k, f in STATS.items()} | {"n_alerts": s["n_alerts"], "n_clusters": len(clusters),
                                                   "n_audited": s["n_audited"]}
