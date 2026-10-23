"""Faixa do orçamento B em que cada candidato é admissível (post hoc, sem simulação).

B entra apenas no portão G3 (alertas/viagem <= B). Os demais portões de
metrics.gates_h2 (congelado) não dependem de B. Este script aplica gates_h2 às
saídas existentes do conjunto reservado (k1_generator_correction/outputs/
raw_k1_holdout.json, SAR na janela uniforme) e informa, por braço e cenário,
os alertas por viagem, os portões que falham independentemente de B e o menor
B que tornaria o braço admissível.

Uso (a partir de artifact/):
    python -I experiments/e11_camera_ready/final_round/budget_range.py $PWD
Saída: final_round/outputs/budget_range.json e budget_range.md
"""
import json
import sys
from pathlib import Path

A = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(A))
from experiments.e10_eaml import metrics as M  # noqa: E402

raw = json.loads((A / "experiments/k1_generator_correction/outputs/raw_k1_holdout.json")
                 .read_text(encoding="utf-8"))
OUT = A / "experiments/e11_camera_ready/final_round/outputs"
SCEN = {"v7": "original", "v7_1": "borderline-peak sensitivity"}
CANDIDATES = ("A2", "A3", "A4", "A5")


def flat(v, arm):
    return [c for run in raw["runs"] for c in run[v]["arms"][arm]["clusters"]]


res, lines = [], ["| Scenario | Arm | Alerts/trip | Gates failing for any B | Admissible for |",
                  "|---|---|---|---|---|"]
for v, name in SCEN.items():
    ref = flat(v, "A1")
    for arm in CANDIDATES:
        g = M.gates_h2(flat(v, arm), ref, 2.5, 0.02, 1.0)
        other = [k for k, x in g.items()
                 if x is False and k not in ("admissible", "G3_budget")]
        apt = g["alerts_per_trip"]
        rng = "no B" if other else f"B >= {apt:.3f}"
        res.append({"scenario": name, "generator": v, "arm": arm,
                    "alerts_per_trip": apt, "gates_failing_independent_of_B": other,
                    "admissible_for": rng, "admissible_at_B_2_5": g["admissible"]})
        lines.append(f"| {name} | {arm} | {apt:.3f} | {', '.join(other) or '—'} | {rng} |")

(OUT / "budget_range.json").write_text(json.dumps(res, indent=1), encoding="utf-8",
                                       newline="\n")
(OUT / "budget_range.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
print("\n".join(lines))
