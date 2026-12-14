"""Before/after reanalysis of the refresh-age correction for EV1 family M (SC1).

Needs a checkout of the EV1 branch (studies/ev1-sc1-reselection, d8079fd) for the SC1
generator and the EV1 runner/metrics: pass it with --ev1-root. The runtime (edge_runtime)
and E10 arms are imported from THIS candidate BEFORE the EV1 modules, so both sides use the
candidate runtime and differ only in EdgePolicy.refresh_age_mode. The "before" side is
checked against historical EV1 evidence: alert lists in ev1/outputs/test/records_*.json.gz
(test seeds 13001-13020) and cluster summaries in ev1/outputs/search/search_log.jsonl
(development seeds 12001-12010).

Seeds 13001-13020 were the EV1 final test. Re-running them here is a labelled reanalysis
of published data (allowed for impact measurement), not a new test.

Usage:
  python -I corrections/scripts/compare_m_ev1.py --ev1-root PATH --set test
  python -I corrections/scripts/compare_m_ev1.py --ev1-root PATH --set dev [--grid-w4] [--nproc 2]
"""
from __future__ import annotations

import argparse
import gzip
import json
import sys
import time
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402

ART = common.CANDIDATE / "artifact"
FAM = METRICS = GRID = None
CACHE = None


def setup(ev1_root: Path, cache: Path):
    global FAM, METRICS, GRID, CACHE
    sys.path.insert(0, str(ART))
    import edge_runtime  # noqa: F401  (candidate runtime, cached before EV1 modules)
    import experiments.e10_eaml.arms  # noqa: F401
    sys.path.insert(0, str(ev1_root / "ev1" / "src"))
    import families as fam
    import metrics as met
    import grid as gr
    assert Path(fam.EAML.__module__ and sys.modules[fam.EAML.__module__].__file__).resolve().is_relative_to(ART), \
        "EV1 runner is not using the candidate runtime"
    FAM, METRICS, GRID = fam, met, gr
    CACHE = cache; cache.mkdir(parents=True, exist_ok=True); fam.CACHE = cache


def run_mode(st, cfg, mode):
    orig = FAM.build_a2_policy
    FAM.build_a2_policy = lambda a2, mh: common.with_mode(orig(a2, mh), mode)
    try:
        return FAM.run(st, "M", cfg)
    finally:
        FAM.build_a2_policy = orig


def job(args):
    ev1_root, cache, seed, items, allow_reserved = args
    if FAM is None:
        setup(Path(ev1_root), Path(cache))
    st = FAM.stream(seed, allow_reserved=allow_reserved)
    out = []
    for it in items:
        t0 = time.time()
        res = {}
        for m in common.MODES:
            recs = run_mode(st, it["cfg"], m)
            res[m] = dict(recs=recs, clusters=METRICS.clusters_of(recs, seed, st["n_trips"]))
        changed = [dict(persona=a["persona"], trip=a["trip"], slot=a["slot"], before=a["alerts"], after=b["alerts"],
                        forced_after=b["forced"])
                   for a, b in zip(res["window_truncated"]["recs"], res["since_last_compute"]["recs"])
                   if (a["alerts"], a["computed"], a["forced"]) != (b["alerts"], b["computed"], b["forced"])]
        out.append(dict(cfg_id=it["cfg_id"], cfg=it["cfg"], seed=seed, exogenous_hash=st["exogenous_hash"],
                        runtime_s=round(time.time() - t0, 2), episodes_changed=len(changed),
                        alerts_changed=sum(1 for c in changed if c["before"] != c["after"]),
                        changed_examples=changed[:20],
                        clusters={m: res[m]["clusters"] for m in common.MODES},
                        before_alerts={(r["persona"], r["trip"], r["slot"]): r["alerts"]
                                       for r in res["window_truncated"]["recs"]} if it.get("keep_alerts") else None))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ev1-root", required=True)
    ap.add_argument("--set", choices=("dev", "test"), required=True)
    ap.add_argument("--grid-w4", action="store_true", help="dev only: all 72 W=4 M configs (selection reanalysis)")
    ap.add_argument("--nproc", type=int, default=2)
    ap.add_argument("--cache", default=str(common.CANDIDATE / "corrections" / "cache_sc1"))
    a = ap.parse_args()
    ev1_root = Path(a.ev1_root).resolve()
    setup(ev1_root, Path(a.cache))
    sel = json.loads((ev1_root / "ev1/outputs/search/selection.json").read_text(encoding="utf-8"))
    if a.set == "test":
        seeds, allow = list(GRID.TEST_SEEDS), True
        ids = sorted({r["selected"] for k, r in sel["selections"].items() if k.startswith("M@") and r["selected"]})
        items = []
        for cid in ids:
            s = next(r["summary"] for k, r in sel["selections"].items() if r["selected"] == cid)
            items.append(dict(cfg_id=cid, cfg={k[4:]: v for k, v in s.items() if k.startswith("cfg.")}, keep_alerts=True))
    else:
        seeds, allow = list(GRID.DEV_SEEDS), False
        allc = GRID.configs("M")
        items = [c for c in allc if c["cfg"]["W"] == 4] if a.grid_w4 else [c for c in allc if c["cfg_id"] == "M108"]
    name = f"m_ev1_{a.set}" + ("_gridw4" if a.grid_w4 else "")
    od = common.out_dir(name)
    env = common.env_record(dict(set=a.set, seeds=seeds, configs=[i["cfg_id"] for i in items],
                                 ev1_root_head=common.git_head(ev1_root), reanalysis_of_published=a.set == "test"))
    for s in seeds:                       # streams generated serially into the cache first
        FAM.stream(s, allow_reserved=allow)
    tasks = [(str(ev1_root), a.cache, s, items[k:k + 12], allow) for s in seeds for k in range(0, len(items), 12)]
    rows = []; t0 = time.time()
    with Pool(a.nproc) as pool:
        for n, res in enumerate(pool.imap_unordered(job, tasks), 1):
            rows.extend(res)
            print(f"{time.strftime('%H:%M:%S')} {n}/{len(tasks)} {time.time() - t0:.0f}s", flush=True)
    # ---- before vs historical evidence
    mism = []
    if a.set == "test":
        for r in rows:
            rec = json.load(gzip.open(ev1_root / f"ev1/outputs/test/records_{r['seed']}.json.gz"))
            hist = {(x["persona"], x["trip"], x["slot"]): x["alerts"] for x in rec["runs"][r["cfg_id"]]}
            bad = [k for k, v in r["before_alerts"].items() if hist.get(k) != v]
            if bad or rec["exogenous_hash"] != r["exogenous_hash"]:
                mism.append(dict(cfg_id=r["cfg_id"], seed=r["seed"], n_bad=len(bad)))
    else:
        log = defaultdict(dict)
        for ln in (ev1_root / "ev1/outputs/search/search_log.jsonl").read_text(encoding="utf-8").splitlines():
            d = json.loads(ln)
            if d["family"] == "M":
                log[d["cfg_id"]][d["seed"]] = d["clusters"]
        keys = ("n_alerts", "n_detected", "delay_sum", "n_stale", "n_dom_reused", "executions_per_episode")
        for r in rows:
            h = {c["persona"]: c for c in log[r["cfg_id"]][r["seed"]]}
            for c in r["clusters"]["window_truncated"]:
                bad = {k: (c[k], h[c["persona"]][k]) for k in keys if abs(c[k] - h[c["persona"]][k]) > 1e-9}
                if bad:
                    mism.append(dict(cfg_id=r["cfg_id"], seed=r["seed"], persona=c["persona"], diffs=bad))
    for r in rows:
        r.pop("before_alerts", None)
    summ = {}
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for m in common.MODES:
            by[r["cfg_id"]][m].extend(r["clusters"][m])
    for cid, d in by.items():
        summ[cid] = {m: METRICS.summarize(d[m]) for m in common.MODES}
        summ[cid]["paired_after_minus_before"] = {
            f: METRICS.paired(d["since_last_compute"], d["window_truncated"], f)
            for f in ("coverage", "coverage_abrupt", "coverage_progressive", "delay_s", "alerts_per_trip",
                      "off_required_per_trip", "executions_per_episode", "forced_requests_per_trip")}
    common.write_json(od / "result.json", dict(env=env, before_vs_historical_mismatches=mism, summary=summ,
                                               episodes_changed={cid: sum(r["episodes_changed"] for r in rows if r["cfg_id"] == cid) for cid in by},
                                               alerts_changed={cid: sum(r["alerts_changed"] for r in rows if r["cfg_id"] == cid) for cid in by},
                                               elapsed_s=round(time.time() - t0, 1)))
    with gzip.open(od / "rows.json.gz", "wt", encoding="utf-8") as f:
        json.dump(rows, f, default=float)
    print("DONE", od, "mismatches", len(mism))


if __name__ == "__main__":
    main()
