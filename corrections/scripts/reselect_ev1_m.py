"""Counterfactual EV1 selection for family M with the corrected refresh age (reanalysis).

Takes the development reanalysis of the 72 W=4 M configurations (both modes) and the
historical search log for the 72 W=8 M configurations (unchanged: W > max_skip_safe), then
applies the EV1 pre-registered selection rule (ev1/src/select_configs.select) for every B
of the EV1 sensitivity. This is NOT a new selection of EV1; it measures whether the
published EV1 selection depends on the defect.
Usage: python -I corrections/scripts/reselect_ev1_m.py --ev1-root PATH
"""
import argparse
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--ev1-root", required=True); a = ap.parse_args()
ev1 = Path(a.ev1_root).resolve()
sys.path.insert(0, str(ev1 / "ev1" / "src"))
import grid  # noqa: E402
import metrics  # noqa: E402
import select_configs as SC  # noqa: E402

run = sorted((common.CANDIDATE / "corrections" / "runs").glob("m_ev1_dev_gridw4_*"))[-1]
rows = json.load(gzip.open(run / "rows.json.gz", "rt", encoding="utf-8"))
cfg = {c["cfg_id"]: c["cfg"] for c in grid.configs("M")}
per = {m: defaultdict(list) for m in common.MODES}
for r in rows:
    for m in common.MODES:
        per[m][r["cfg_id"]].extend(r["clusters"][m])
hist = defaultdict(list)
for ln in (ev1 / "ev1/outputs/search/search_log.jsonl").read_text(encoding="utf-8").splitlines():
    d = json.loads(ln)
    if d["family"] == "M":
        hist[d["cfg_id"]].extend(d["clusters"])


def summ_for(mode):
    out = {}
    for cid, c in cfg.items():
        cl = per[mode][cid] if c["W"] == 4 else hist[cid]
        assert len(cl) == 120, (cid, len(cl))
        s = metrics.summarize(cl); s.update(cfg_id=cid, family="M", **{"cfg." + k: v for k, v in c.items()})
        out[cid] = s
    return out


res = {}
for m in common.MODES:
    sm = summ_for(m)
    res[m] = {f"M@{B:.2f}": SC.select(sm, "M", B) for B in SC.B_SENS}
hist_sel = json.loads((ev1 / "ev1/outputs/search/selection.json").read_text(encoding="utf-8"))["selections"]
table = []
for key in res["window_truncated"]:
    b, c, h = res["window_truncated"][key], res["since_last_compute"][key], hist_sel[key]
    pick = lambda r: (r["selected"], None if not r["selected"] else {k: round(r["summary"][k], 4) for k in
                      ("coverage", "delay_s", "alerts_per_trip", "alerts_per_trip_u90", "sar", "executions_per_episode")})
    table.append(dict(key=key, historical_selected=h["selected"], before_rerun=pick(b), after=pick(c),
                      n_feasible_before=b["n_feasible"], n_feasible_after=c["n_feasible"],
                      same_selection=b["selected"] == c["selected"], before_matches_historical=b["selected"] == h["selected"]))
od = common.out_dir("ev1_m_reselection")
common.write_json(od / "result.json", dict(env=common.env_record(dict(ev1_root_head=common.git_head(ev1),
                                                                       source_run=str(run.relative_to(common.CANDIDATE)))),
                                           table=table))
for t in table:
    print(t["key"], "hist", t["historical_selected"], "before", t["before_rerun"][0], "after", t["after"][0],
          "feasible", t["n_feasible_before"], "->", t["n_feasible_after"])
