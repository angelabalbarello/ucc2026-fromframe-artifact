"""EV1 — busca nas sementes de DESENVOLVIMENTO 12001–12010 (retomável).
Uso: python -I ev1/src/search.py [n_proc]
Registro: ev1/outputs/search/search_log.jsonl (uma linha por família×config×semente)."""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import families as FAM  # noqa: E402
import grid  # noqa: E402
import metrics  # noqa: E402

OUT = FAM.ROOT / "ev1" / "outputs" / "search"
LOG = OUT / "search_log.jsonl"


def task(args):
    seed, fam, items = args
    st = FAM.stream(seed)
    lines = []
    for it in items:
        t0 = time.time()
        recs = FAM.run(st, fam, it["cfg"])
        cl = metrics.clusters_of(recs, seed, st["n_trips"])
        lines.append(dict(cfg_id=it["cfg_id"], family=fam, cfg=it["cfg"], seed=seed,
                          exogenous_hash=st["exogenous_hash"], runtime_s=round(time.time() - t0, 2),
                          clusters=cl))
    return lines


def main():
    for s in grid.DEV_SEEDS:
        assert s not in grid.TEST_SEEDS
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    OUT.mkdir(parents=True, exist_ok=True)
    done = set()
    if LOG.exists():
        for ln in LOG.read_text(encoding="utf-8").splitlines():
            d = json.loads(ln); done.add((d["cfg_id"], d["seed"]))
    for s in grid.DEV_SEEDS:            # gera os fluxos antes (em série, cache)
        FAM.stream(s)
    tasks = []
    for fam in "MSF":                   # M primeiro (mais lento)
        cfgs = grid.configs(fam)
        for s in grid.DEV_SEEDS:
            todo = [c for c in cfgs if (c["cfg_id"], s) not in done]
            for k in range(0, len(todo), 12):
                tasks.append((s, fam, todo[k:k + 12]))
    t0 = time.time(); n = 0
    with Pool(nproc) as pool, open(LOG, "a", encoding="utf-8") as f:
        for lines in pool.imap_unordered(task, tasks):
            for d in lines:
                f.write(json.dumps(d) + "\n")
            f.flush(); n += 1
            print(f"{time.strftime('%H:%M:%S')} {n}/{len(tasks)} {lines[0]['family']} seed {lines[0]['seed']} "
                  f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
