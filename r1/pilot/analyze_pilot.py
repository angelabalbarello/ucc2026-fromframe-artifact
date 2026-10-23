"""R1 piloto — agregação. Lê r1/pilot/outputs/pilot_*.json e escreve pilot_summary.{json,md}.
Inferência pareada por cluster persona×semente (60 clusters no piloto)."""
import json
import sys
from pathlib import Path

R1 = Path(__file__).resolve().parents[1]
ART = R1.parent / "artifact"
sys.path.insert(0, str(ART))
from experiments.e10_eaml import metrics as M  # noqa: E402

OUT = R1 / "pilot" / "outputs"
FIELDS = ["recall", "recall_abrupt", "recall_progressive", "tta_ef", "delay_detected",
          "far_per_trip", "alerts_per_trip", "redundant_per_trip", "sar", "exec_per_trip",
          "force_per_trip"]
CAT = {"N": "Normal", "A": "Atencao", "L": "Alerta", "C": "Critico"}

runs = [json.loads(p.read_text()) for p in sorted(OUT.glob("pilot_*.json"))]
envs = sorted({r["env"] for r in runs})
summ, lines = {}, []
for env in envs:
    rs = [r for r in runs if r["env"] == env]
    arms = list(rs[0]["arms"])
    cl = {a: [c for r in rs for c in r["arms"][a]["clusters"]] for a in arms}
    summ[env] = {"seeds": sorted(r["seed"] for r in rs), "arms": {}}
    for a in arms:
        means = {f: (sum(c[f] for c in cl[a] if c.get(f) is not None) /
                     max(1, sum(1 for c in cl[a] if c.get(f) is not None))) for f in FIELDS}
        fa = {}
        for r in rs:
            for rec, d in r["arms"][a]["by_recipe"].items():
                fa[CAT[rec[0]]] = fa.get(CAT[rec[0]], 0) + d["false_alerts"]
        ntrips = 12 * 20 * len(rs)
        entry = {"means": means, "fa_per_trip_by_category": {k: v / ntrips for k, v in fa.items()}}
        if a != "A1":
            g = M.gates_h2(cl[a], cl["A1"], 2.5, 0.02, 1.0)
            entry["gates_vs_A1"] = {k: v for k, v in g.items() if k.startswith("G") or k in ("admissible", "alerts_per_trip")}
            entry["paired_vs_A1"] = {f: M.paired_diff(cl[a], cl["A1"], f) for f in
                                     ("recall", "recall_abrupt", "tta_ef", "far_per_trip",
                                      "alerts_per_trip", "sar", "redundant_per_trip")}
        summ[env]["arms"][a] = entry

(OUT.parent / "pilot_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
hdr = "| Env | Arm | Recall | Rec. abr. | TTA_ef (s) | Delay det. (s) | FAR/trip | FA N/A/L/Cpre | Alerts/trip | Redund./trip | SAR12 | Exec/trip | Adm. (B=2.5) |"
lines = [hdr, "|" + "---|" * 13]
for env in envs:
    for a, e in summ[env]["arms"].items():
        m = e["means"]; fa = e["fa_per_trip_by_category"]
        adm = e.get("gates_vs_A1", {}).get("admissible", "ref")
        lines.append(f"| {env} | {a} | {m['recall']:.3f} | {m['recall_abrupt']:.3f} | {m['tta_ef']:.2f} | "
                     f"{m['delay_detected']:.2f} | {m['far_per_trip']:.3f} | "
                     f"{fa.get('Normal',0):.2f}/{fa.get('Atencao',0):.2f}/{fa.get('Alerta',0):.2f}/{fa.get('Critico',0):.2f} | "
                     f"{m['alerts_per_trip']:.3f} | {m['redundant_per_trip']:.3f} | {m['sar']:.4f} | "
                     f"{m['exec_per_trip']:.1f} | {adm} |")
(OUT.parent / "pilot_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
