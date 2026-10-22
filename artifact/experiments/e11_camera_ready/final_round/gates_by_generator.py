"""V5 - portoes H2 (metrics.gates_h2 congelado) de A2 e A3 vs A1, v7 e v7.1, a partir
de raw_k1_holdout.json (SAR uniforme). Uso: python experiments/e11_camera_ready/final_round/gates_by_generator.py <artifact>"""
import sys, json
A=sys.argv[1]; sys.path.insert(0,A)
from experiments.e10_eaml import metrics as M
raw=json.load(open(A+"/experiments/k1_generator_correction/outputs/raw_k1_holdout.json"))
print(type(raw).__name__, list(raw.keys())[:5] if isinstance(raw,dict) else len(raw))
def flat(v,arm):
    return [c for run in raw["runs"] for c in run[v]["arms"][arm]["clusters"]]
for v in ("v7","v7_1"):
    for arm in ("A2","A3"):
        c=flat(v,arm); r=flat(v,"A1")
        g=M.gates_h2(c,r,2.5,0.02,1.0)
        D=g["diagnostics"]
        print(v,arm,"admissible",g["admissible"],"fails",[k for k,val in g.items() if val is False],
              "alerts",round(g["alerts_per_trip"],3),
              {k:(round(D[k]["mean"],4),round(D[k]["u90"],3)) for k in ("d_tta_ef","d_tta_ef_abrupt","d_tta_ef_progressive","d_recall","d_recall_abrupt","d_recall_progressive","d_far","sup_sar","sup_redundant_per_trip")},
              "G5",g["G5_dimensions"])
