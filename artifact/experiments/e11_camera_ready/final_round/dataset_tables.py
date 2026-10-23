"""Tabelas suplementares S1 (receitas) e S1b (personas) do conjunto sintético.

Não gera episódios nem roda braços: lê as definições congeladas (gerador v7,
cenários E10, personas) e saídas já existentes:
  * experiments/k1_generator_correction/outputs/summary_k1.json
      (holdout/by_recipe/<cenário>/<braço>: episódios e falsos alertas, 20 seeds)
  * experiments/e11_camera_ready/final_round/outputs/latent_peaks_seed3001.json
      (pico latente p_true = y_clean*risk_mod por receita, seed 3001)

Uso (a partir de artifact/):
    python -I experiments/e11_camera_ready/final_round/dataset_tables.py $PWD
Saídas em final_round/outputs/: table_S1_recipes.csv, table_S1_recipes.md,
table_S1b_personas.md
"""
import csv
import json
import sys
from pathlib import Path

A = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(A))
from experiments.e10_eaml import scenarios as S  # noqa: E402

OUT = A / "experiments/e11_camera_ready/final_round/outputs"
summ = json.loads((A / "experiments/k1_generator_correction/outputs/summary_k1.json")
                  .read_text(encoding="utf-8"))["holdout"]["by_recipe"]
peaks = json.loads((OUT / "latent_peaks_seed3001.json").read_text(encoding="utf-8"))

SLOT_OF = {"Normal": "N", "Atencao": "A", "Alerta": "L"}
SLOTS_PER_TRIP = {k: S.TRIP_SLOTS.count(k) for k in set(S.TRIP_SLOTS)}
LABEL_EN = {"Normal": "normal", "Atencao": "attention", "Alerta": "borderline (alert)",
            "Critico": "critical"}

ORDER = {"N": 0, "A": 1, "L": 2, "C": 3}
rows = []
for rid in sorted(S.RECIPES_ALL, key=lambda k: (ORDER[k[0]], k)):
    spec = S.RECIPES_ALL[rid]
    cat = spec["categoria"]
    if cat == "Critico":
        slot = "CP" if spec.get("progressive") else "CA"
        curve = "critical_progressive" if spec.get("progressive") else spec["curve"]
        cls = "critical (progressive)" if spec.get("progressive") else "critical (abrupt)"
    else:
        slot, curve, cls = SLOT_OF[cat], spec["curve"], LABEL_EN[cat]
    pool = S.SLOT_POOLS[slot]
    key = f"{cat}:{rid}"
    pk7, pk71 = peaks["v7"][key], peaks["v7_1"][key]
    r = {
        "recipe": rid, "class": cls, "slot": slot,
        "slots_per_trip": SLOTS_PER_TRIP[slot],
        "draw_prob_within_slot": f"1/{len(pool)}",
        "curve": curve, "declared_target": spec["risk_target"],
        "holdout_episodes": summ["v7"]["A1"][rid]["n"],
        "latent_peak_orig_p50": pk7["p50"],
        "latent_peak_orig_p10_p90": f"{pk7['p10']:.2f}-{pk7['p90']:.2f}",
        "latent_peak_sens_p50": pk71["p50"],
    }
    for scen, tag in (("v7", "orig"), ("v7_1", "sens")):
        for arm in ("A0", "A1", "A2"):
            r[f"FA_{arm}_{tag}"] = summ[scen][arm][rid]["false_alerts"]
    rows.append(r)

with open(OUT / "table_S1_recipes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

tot = {k: sum(r[k] for r in rows) for k in rows[0] if k.startswith("FA_")}
tot["holdout_episodes"] = sum(r["holdout_episodes"] for r in rows)

hdr = ("| Recipe | Class | Slots/trip (draw) | Curve | Declared target | "
       "Latent peak p50 (p10-p90), original | Latent peak p50, sensitivity | "
       "Holdout episodes | False alerts A0 / A1 / A2, original | "
       "False alerts A0 / A1 / A2, sensitivity |")
lines = [hdr, "|" + "---|" * 10]
for r in rows:
    lines.append(
        f"| {r['recipe']} | {r['class']} | {r['slots_per_trip']} ({r['draw_prob_within_slot']}) | "
        f"`{r['curve']}` | {r['declared_target']:.2f} | "
        f"{r['latent_peak_orig_p50']:.2f} ({r['latent_peak_orig_p10_p90']}) | "
        f"{r['latent_peak_sens_p50']:.2f} | {r['holdout_episodes']:,} | "
        f"{r['FA_A0_orig']:,} / {r['FA_A1_orig']:,} / {r['FA_A2_orig']:,} | "
        f"{r['FA_A0_sens']:,} / {r['FA_A1_sens']:,} / {r['FA_A2_sens']:,} |")
lines.append(
    f"| **Total** | | 12 | | | | | {tot['holdout_episodes']:,} | "
    f"{tot['FA_A0_orig']:,} / {tot['FA_A1_orig']:,} / {tot['FA_A2_orig']:,} | "
    f"{tot['FA_A0_sens']:,} / {tot['FA_A1_sens']:,} / {tot['FA_A2_sens']:,} |")
(OUT / "table_S1_recipes.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

pl = ["| Persona | Risk exposure (risk_mod) | Observability | Responsiveness | Fatigue |",
      "|---|---|---|---|---|"]
for p in S.ALL_PERSONAS:
    o, resp, fat = S.PERSONA_PROFILES[p]
    pl.append(f"| {p} | {S._personas.PERSONAS[p].risk_mod:.2f} | {o:.2f} | {resp:.2f} | {fat:.2f} |")
(OUT / "table_S1b_personas.md").write_text("\n".join(pl) + "\n", encoding="utf-8", newline="\n")

print("\n".join(lines))
print()
print("\n".join(pl))
