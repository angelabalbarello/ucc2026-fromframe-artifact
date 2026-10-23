"""EV1 — TESTE FINAL nas sementes 13001–13020. Execução ÚNICA (EV1_PROTOCOL.md §7).

Pré-condições verificadas antes de gerar qualquer fluxo de teste:
  - ev1/docs/FREEZE.sha256 confere com os arquivos congelados;
  - não existe ev1/outputs/test/TEST_LOCK (criado no início; impede segunda execução).
Executa: as configurações selecionadas para todos os B da sensibilidade e, para as três
selecionadas com B = 2.5, a contraparte com computação em todos os quadros.

Uso: python -I ev1/src/run_test.py [n_proc]
"""
import gzip
import hashlib
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import families as FAM  # noqa: E402
import grid  # noqa: E402

ROOT = FAM.ROOT
OUT = ROOT / "ev1" / "outputs" / "test"
LOCK = OUT / "TEST_LOCK"
FREEZE = ROOT / "ev1" / "docs" / "FREEZE.sha256"


def verify_freeze():
    bad = []
    for ln in FREEZE.read_text(encoding="utf-8").splitlines():
        h, p = ln.split(None, 1)
        if hashlib.sha256((ROOT / p.strip()).read_bytes()).hexdigest() != h:
            bad.append(p)
    if bad:
        raise SystemExit(f"FREEZE não confere: {bad}")


def plan():
    sel = json.loads((ROOT / "ev1/outputs/search/selection.json").read_text(encoding="utf-8"))
    runs = {}
    for key, r in sel["selections"].items():
        if r["selected"]:
            fam = r["family"]; cid = r["selected"]
            cfg = {k[4:]: v for k, v in r["summary"].items() if k.startswith("cfg.")}
            runs.setdefault(cid, dict(run_id=cid, family=fam, cfg=cfg, all_frames=False, selected_for=[]))
            runs[cid]["selected_for"].append(key)
    for f in "SFM":
        r = sel["selections"][f"{f}@2.50"]
        if r["selected"]:
            base = runs[r["selected"]]
            runs[r["selected"] + "-all"] = dict(run_id=r["selected"] + "-all", family=f, cfg=base["cfg"],
                                                all_frames=True, selected_for=[f"{f}@2.50 (contraparte, todos os quadros)"])
    return list(runs.values())


def job(args):
    seed, runs = args
    t0 = time.time()
    st = FAM.stream(seed, allow_reserved=True)
    out = dict(seed=seed, n_trips=st["n_trips"], exogenous_hash=st["exogenous_hash"], runs={})
    for r in runs:
        out["runs"][r["run_id"]] = FAM.run(st, r["family"], r["cfg"], all_frames=r["all_frames"])
    with gzip.open(OUT / f"records_{seed}.json.gz", "wt", encoding="utf-8") as f:
        json.dump(out, f)
    return seed, round(time.time() - t0, 1)


def main():
    verify_freeze()
    OUT.mkdir(parents=True, exist_ok=True)
    if LOCK.exists():
        raise SystemExit("TEST_LOCK existe: o teste final já foi executado e não é repetido.")
    runs = plan()
    LOCK.write_text(json.dumps(dict(started=time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                                    seeds=list(grid.TEST_SEEDS), runs=runs), indent=1), encoding="utf-8")
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    with Pool(nproc) as pool:
        for seed, dt in pool.imap_unordered(job, [(s, runs) for s in grid.TEST_SEEDS]):
            print(time.strftime("%H:%M:%S"), seed, dt, flush=True)
    (OUT / "TEST_DONE").write_text(time.strftime("%Y-%m-%dT%H:%M:%S%z"), encoding="utf-8")


if __name__ == "__main__":
    main()
