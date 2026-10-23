"""R1 piloto — braços ORIGINAIS, configurações congeladas do E10, SEM retuning, nos
ambientes E0–E4 e apenas em sementes de DESENVOLVIMENTO (201–205).

Mede a sensibilidade das configurações existentes ao ambiente; não é comparação de
métodos reotimizados. Saídas em r1/pilot/outputs/ (nenhum arquivo do artefato é escrito).

Uso: python -I r1/pilot/run_pilot.py <env,...> <seed,...> [workers]
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

R1 = Path(__file__).resolve().parents[1]
ART = R1.parent / "artifact"
sys.path[:0] = [str(ART), str(R1 / "sim")]
import scenarios_r1 as R  # noqa: E402
from experiments.e10_eaml import arms, metrics  # noqa: E402
from experiments.e11_camera_ready import posthoc as P  # noqa: E402

OUT = R1 / "pilot" / "outputs"
assert ART not in OUT.parents, "saida nao pode ficar dentro do artefato"
SPEC = P.SPEC
A0C, A1C, A2C, MH = SPEC["a0_config"], SPEC["a1_candidate"], SPEC["a2_config"], SPEC["mheg_config"]
DEV = set(SPEC["dev_seeds"])


def by_recipe(recs):
    out = {}
    for r in recs:
        o = metrics.episode_outcomes(r)
        d = out.setdefault(r["recipe"], {"n": 0, "alerts": 0, "false_alerts": 0, "detected": 0, "crit": 0})
        d["n"] += 1; d["alerts"] += r["n_alerts"]; d["false_alerts"] += o["false_alerts"]
        if o["critical"]:
            d["crit"] += 1; d["detected"] += int(o["detected"])
    return out


def job(args):
    env, seed = args
    assert seed in DEV, "piloto restrito a sementes de desenvolvimento"
    t0 = time.time()
    sd = R.generate_seed_r1(seed, env, P.PERS, P.NTR)
    tg = time.time() - t0
    arms_recs = {
        "A0": arms.run_a0(sd, A0C, MH),
        "A1": P.run_a1x(sd, A1C, MH),
        "A1F": P.run_a1x(sd, A1C, MH, fresh=True),
        "A2": P.run_a2x(sd, A2C, MH),
        "A3": P.run_a3x(sd, A2C, MH),
    }
    res = {"env": env, "seed": seed, "exogenous_hash": sd.exogenous_hash,
           "t_generate_s": round(tg, 1), "t_total_s": None, "arms": {}}
    for a, recs in arms_recs.items():
        cl = P.clusters(recs, seed)
        for c in cl:
            c.pop("_rho12", None)
        res["arms"][a] = {"clusters": cl, "by_recipe": by_recipe(recs)}
    res["t_total_s"] = round(time.time() - t0, 1)
    return res


if __name__ == "__main__":
    envs = sys.argv[1].split(","); seeds = [int(s) for s in sys.argv[2].split(",")]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(e, s) for e in envs for s in seeds]
    with Pool(workers) as pool:
        for r in pool.imap_unordered(job, jobs):
            f = OUT / f"pilot_{r['env']}_{r['seed']}.json"
            f.write_text(json.dumps(r), encoding="utf-8")
            print(r["env"], r["seed"], "t", r["t_total_s"], "s", flush=True)
