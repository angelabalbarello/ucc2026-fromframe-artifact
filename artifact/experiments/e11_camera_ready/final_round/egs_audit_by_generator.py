"""V3 - contraste minimo post-hoc: auditoria do relogio da guarda (egs_audit.job,
codigo congelado do E11, sem alteracao) sob o gerador v7.1, mesmas sementes de
holdout. Nenhum parametro alterado. Uso: python experiments/e11_camera_ready/final_round/egs_audit_by_generator.py <artifact> <out.json> <version>"""
import sys, json
A, OUTF, VER = sys.argv[1], sys.argv[2], sys.argv[3]; sys.path.insert(0, A)
from multiprocessing import Pool
from experiments.k1_generator_correction import genswitch as G
G.use(VER)
from experiments.e11_camera_ready import egs_audit as E, posthoc as P
from experiments.e10_eaml import metrics
def job(s):
    G.use(VER); return E.job(s)
if __name__ == "__main__":
    with Pool(int(sys.argv[4]) if len(sys.argv)>4 else 4) as pool:
        raw = pool.map(job, P.SPEC["holdout_seeds"])
    arms = ("A1","A1C","A2","A2T")
    cl = {a:[c for r in raw for c in r[a]] for a in arms}
    out = {"generator": VER, "means": {a:{f:E.P_mean(cl[a],f) for f in ("recall","recall_abrupt","tta_ef","far_per_trip","alerts_per_trip","sar","redundant_per_trip")} for a in arms}, "paired": {}}
    for x,y in (("A2","A1"),("A2T","A1"),("A2","A1C"),("A2T","A2"),("A1C","A1")):
        out["paired"][f"{x}-{y}"] = {f:metrics.paired_diff(cl[x],cl[y],f) for f in ("recall","recall_abrupt","tta_ef","far_per_trip","alerts_per_trip","sar","redundant_per_trip")}
    json.dump(out, open(OUTF,"w"), indent=1, default=str)
    for k,d in out["paired"].items():
        print(k, {f: f"{v['mean']:+.3f} [{v['ci95'][0]:+.3f},{v['ci95'][1]:+.3f}]" for f,v in d.items()})
    print(json.dumps(out["means"], indent=0))
