"""EV1 — ANÁLISE EXPLORATÓRIA PÓS-TESTE (não pré-registrada; não altera seleção nem veredito).
Decompõe as perdas de críticos das execuções do teste e recalcula, por código independente
de metrics.py, cobertura, carga e alertas fora de eventos requeridos (verificação cruzada).
Uso: python -I ev1/src/exploratory_misses.py"""
import gzip, json
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
T = ROOT / "ev1/outputs/test"; O = ROOT / "ev1/outputs/posttest_exploratory"
lock = json.loads((T / "TEST_LOCK").read_text(encoding="utf-8"))
amax = {r["run_id"]: r["cfg"]["amax"] for r in lock["runs"]}
miss = defaultdict(lambda: defaultdict(int)); tot = defaultdict(lambda: [0, 0, 0, 0, 0])
for s in range(13001, 13021):
    d = json.load(gzip.open(T / f"records_{s}.json.gz", "rt", encoding="utf-8"))
    for rid, recs in d["runs"].items():
        used = defaultdict(int)
        for r in recs:
            key = (r["persona"], r["trip"])
            pre = sum(1 for t in r["alerts"] if t < r["match_start"]) if r["requires"] else len(r["alerts"])
            t_ = tot[rid]; t_[2] += len(r["alerts"])
            if r["requires"]:
                t_[0] += 1
                hit = any(r["match_start"] <= t < r["match_end"] for t in r["alerts"])
                t_[1] += hit
                if not hit:
                    m = miss[rid]; m["total"] += 1
                    m["orçamento A_max esgotado antes do onset" if used[key] + pre >= amax[rid] else "com orçamento disponível"] += 1
                    m["progressivo" if r["progressive"] else "abrupto"] += 1
            else:
                t_[3] += pre
            used[key] += len(r["alerts"])
        tot[rid][4] += len(recs)
out = {rid: dict(misses=dict(miss[rid]), coverage_pooled=v[1] / v[0], alerts_per_trip_pooled=v[2] / (v[4] / 12),
                 off_required_per_trip_pooled=v[3] / (v[4] / 12)) for rid, v in tot.items()}
(O / "misses_and_crosscheck.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
md = ["# EV1 — Exploratório pós-teste: perdas e verificação cruzada (não pré-registrado)", "",
      "| Execução | A_max | Perdas | Orçamento esgotado | Com orçamento | Abruptos | Progressivos | Cobertura (agregada) | Alertas/viagem (agregado) | Fora de req./viagem |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for rid in amax:
    m = miss[rid]; o = out[rid]
    md.append(f"| {rid} | {amax[rid]} | {m['total']} | {m['orçamento A_max esgotado antes do onset']} | {m['com orçamento disponível']} | "
              f"{m['abrupto']} | {m['progressivo']} | {o['coverage_pooled']:.4f} | {o['alerts_per_trip_pooled']:.4f} | {o['off_required_per_trip_pooled']:.4f} |")
(O / "misses_and_crosscheck.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
