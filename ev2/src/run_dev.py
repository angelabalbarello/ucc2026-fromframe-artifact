"""EV2 — development runner (development seeds 14002-14011 only; decision P6). Resumable and idempotent.

Each (arm, seed) unit appends one JSON line to ev2/outputs/dev/dev_log.jsonl with the code
hash, the arm hash, the generator hash and the per-cluster counters. A unit already present
with the same hashes is skipped; a unit present with DIFFERENT hashes stops the run (no
silent mixing of code versions). Final seeds cannot be reached: streams are requested in
mode "dev", which the seed guard refuses for any non-development seed.

Usage: python -I ev2/src/run_dev.py [--arms A,B,...] [--seeds 14002,14003] [--nproc 2]
       python -I ev2/src/run_dev.py --dry-run     (lists the planned units)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan as PLAN  # noqa: E402
import seeds as SEEDS  # noqa: E402

OUT = PLAN.EV2 / "outputs" / "dev"
LOG = OUT / "dev_log.jsonl"


def unit(args):
    seed, arm_ids, code_h = args
    import arms as ARMS
    import evmetrics as MET
    import stream as STR
    st = STR.stream(seed, mode="dev")
    catalogue = PLAN.arms(); lines = []
    for aid in arm_ids:
        a = catalogue[aid]; t0 = time.time()
        recs = ARMS.run_m(st, a) if a["kind"] == "M" else ARMS.run_sf(st, a["kind"], a["cfg"])
        cl = MET.clusters_of(recs, seed, st["n_trips"], amax=a["cfg"]["amax"])
        lines.append(dict(arm=aid, seed=seed, arm_hash=PLAN.arm_hash(a), code_hash=code_h,
                          generator_hash=st["generator_hash"], exogenous_hash=st["exogenous_hash"],
                          runtime_s=round(time.time() - t0, 2), clusters=cl))
    return lines


def load_log():
    done = {}
    if LOG.exists():
        for ln in LOG.read_text(encoding="utf-8").splitlines():
            d = json.loads(ln); done[(d["arm"], d["seed"])] = d
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="")
    ap.add_argument("--seeds", default="")
    ap.add_argument("--nproc", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    catalogue = PLAN.arms()
    arm_ids = [x for x in a.arms.split(",") if x] or list(catalogue)
    seeds = [int(x) for x in a.seeds.split(",") if x] or sorted(SEEDS.DEV)
    for s in seeds:
        SEEDS.check(s, "dev")
    code_h = PLAN.code_hash()
    done = load_log()
    for (aid, s), d in done.items():
        if aid in arm_ids and s in seeds and (d["code_hash"] != code_h or d["arm_hash"] != PLAN.arm_hash(catalogue[aid])):
            raise SystemExit(f"dev_log has ({aid},{s}) from another code/arm version; use a new output directory")
    todo = {s: [x for x in arm_ids if (x, s) not in done] for s in seeds}
    tasks = [(s, ids[i:i + 4], code_h) for s, ids in todo.items() for i in range(0, len(ids), 4) if ids]
    print(f"code_hash {code_h[:16]}; {sum(len(v) for v in todo.values())} units in {len(tasks)} tasks")
    if a.dry_run or not tasks:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with Pool(a.nproc) as pool, open(LOG, "a", encoding="utf-8") as f:
        for n, lines in enumerate(pool.imap_unordered(unit, tasks), 1):
            for d in lines:
                f.write(json.dumps(d) + "\n")
            f.flush()
            print(f"{time.strftime('%H:%M:%S')} {n}/{len(tasks)} seed {lines[0]['seed']} "
                  f"{[d['arm'] for d in lines]} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
