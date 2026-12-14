"""Builds corrections/RESULTS_BEFORE_AFTER.csv from the reanalysis outputs in corrections/runs/.
Columns: commit, scenario, seeds, arm, config, metric, before, after, delta, evidence.
"before" = refresh_age_mode "window_truncated" (v1.1.0 behaviour), "after" = "since_last_compute".
Usage: python -I corrections/scripts/build_results_table.py
"""
import csv
import json
from pathlib import Path

C = Path(__file__).resolve().parents[2]
RUNS = C / "corrections" / "runs"
rows = []


def add(commit, scen, seeds, arm, cfg, metric, b, a, ev):
    d = None if (b is None or a is None) else a - b
    rows.append(dict(commit=commit, scenario=scen, seeds=seeds, arm=arm, config=cfg, metric=metric,
                     before=b, after=a, delta=d, evidence=ev))


for d in sorted(RUNS.glob("a2_*")):
    r = json.loads((d / "result.json").read_text(encoding="utf-8")); e = r["env"]
    s = e["seeds"]; seeds = f"{min(s)}-{max(s)}"
    b, a = r["summary"]["window_truncated"], r["summary"]["since_last_compute"]
    for k in b:
        if isinstance(b[k], (int, float)) and not isinstance(b[k], bool):
            add(e["candidate_head"][:7], f"E10 {e['scenario']} (A2, W=8)", seeds, "A2", "spec_e10.json a2_config",
                k, b[k], a.get(k), str((d / "result.json").relative_to(C)))
    add(e["candidate_head"][:7], f"E10 {e['scenario']} (A2, W=8)", seeds, "A2", "spec_e10.json a2_config",
        "episodes_with_any_change", 0, r["episodes_changed"], str((d / "result.json").relative_to(C)))

KEYS = ("coverage", "coverage_abrupt", "coverage_progressive", "delay_s", "alerts_per_trip", "alerts_per_trip_u90",
        "off_required_per_trip", "repeats_in_required_per_trip", "redundant_class_per_trip", "sar",
        "dominant_reused_frac", "executions_per_episode", "forced_requests_per_trip", "forced_not_otherwise_per_trip",
        "n_alerts")
for d in sorted(RUNS.glob("m_ev1_*")):
    r = json.loads((d / "result.json").read_text(encoding="utf-8")); e = r["env"]
    s = e["seeds"]; seeds = f"{min(s)}-{max(s)}"
    scen = "SC1 EV1 " + ("test (reanalysis of published test)" if e["set"] == "test" else "development")
    for cid, sm in sorted(r["summary"].items()):
        b, a = sm["window_truncated"], sm["since_last_compute"]
        for k in KEYS:
            add(e["candidate_head"][:7], scen, seeds, cid, f"EV1 {cid} (selection.json / grid.py)",
                k, b.get(k), a.get(k), str((d / "result.json").relative_to(C)))
        add(e["candidate_head"][:7], scen, seeds, cid, "", "episodes_with_any_change", 0, r["episodes_changed"][cid],
            str((d / "result.json").relative_to(C)))
        add(e["candidate_head"][:7], scen, seeds, cid, "", "episodes_with_changed_alerts", 0, r["alerts_changed"][cid],
            str((d / "result.json").relative_to(C)))

out = C / "corrections" / "RESULTS_BEFORE_AFTER.csv"
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(out, len(rows))
