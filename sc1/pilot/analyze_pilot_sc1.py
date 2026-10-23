"""SC1 — análise do piloto (sementes de desenvolvimento). Nenhum ajuste é escolhido aqui.

Unidade de inferência: cluster persona×semente (50 clusters com 5 sementes). Contrastes
pareados por cluster, IC 95% normal (média ± 1,96·EP). Δt = 10/96 s por quadro.

Uso: python -I sc1/pilot/analyze_pilot_sc1.py
Saídas: sc1/pilot/outputs/pilot_summary.{json,md}
"""
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "sc1" / "pilot" / "outputs"
DT = 10.0 / 96
ARMS = ("REF", "A1", "A2", "A2-all", "A2T", "REF-G2", "A1-G2", "A2T-G1")
AMAX = {"REF": 3, "A1": 3, "A2": 4, "A2-all": 4, "A2T": 4, "REF-G2": 4, "A1-G2": 4, "A2T-G1": 3}
THETA = {"REF": 0.55, "A1": 0.55, "A2": 0.65, "A2-all": 0.65, "A2T": 0.65, "REF-G2": 0.65, "A1-G2": 0.65, "A2T-G1": 0.55}
CONTRASTS = [("A1", "REF", "seletividade em A1 (mesma regra e guarda; só a computação difere)"),
             ("A2", "A2-all", "seletividade em A2 (mesma regra e guarda; só a computação difere)"),
             ("A2T", "A2", "relógio da guarda de A2 (por quadro vs. só quando consultada)"),
             ("A1-G2", "REF-G2", "seletividade em A1 com a guarda de A2 (só a computação difere)"),
             ("A2T", "A1-G2", "escore de decisão: R_E/W=8 com OSSL vs. último p (mesma guarda, relógio e MHEG)"),
             ("A2T-G1", "A1", "escore de decisão com a guarda de A1 (mesma guarda, relógio e MHEG)"),
             ("A1-G2", "A1", "parâmetros da guarda: os de A2 vs. os de A1 (mesmo escore e MHEG)"),
             ("A2", "A1", "A2 vs. A1 congelados (difere em escore, limiares, A_max, relógio e computação)"),
             ("A2", "REF", "A2 congelado vs. referência simples")]

import sys  # noqa: E402
sys.path[:0] = [str(ROOT / "sc1" / "sim"), str(ROOT / "artifact")]
import sc1  # noqa: E402

files = sorted(OUT.glob("records_*.json"))
runs = [json.loads(f.read_text(encoding="utf-8")) for f in files]
assert all(r["check"]["a1_equal"] and r["check"]["a2_equal"] for r in runs)
seeds = [r["seed"] for r in runs]


def cluster_metrics(recs, n_trips):
    req = [r for r in recs if r["requires"]]
    det = {"all": [], "abrupt": [], "progressive": []}
    delays = []
    off = defaultdict(int); rep_req = 0; red = 0; n_al = 0
    ev = []
    for r in recs:
        n_al += len(r["alerts"]); red += sum(i["red"] for i in r["ev"]); ev += r["ev"]
        if r["requires"]:
            inside = [t for t in r["alerts"] if r["match_start"] <= t < r["match_end"]]
            off["C_pre"] += sum(1 for t in r["alerts"] if t < r["match_start"])
            hit = bool(inside)
            det["all"].append(hit); det["progressive" if r["progressive"] else "abrupt"].append(hit)
            if hit:
                delays.append((inside[0] - r["onset"]) * DT)
                rep_req += len(inside) - 1
        else:
            off[r["cat"]] += len(r["alerts"])
    comp = sum(r["computed"] for r in recs)
    m = dict(
        coverage=np.mean(det["all"]) if det["all"] else None,
        coverage_abrupt=np.mean(det["abrupt"]) if det["abrupt"] else None,
        coverage_progressive=np.mean(det["progressive"]) if det["progressive"] else None,
        delay_s=np.mean(delays) if delays else None,
        alerts_per_trip=n_al / n_trips,
        off_required_per_trip=sum(off.values()) / n_trips,
        off_normal_per_trip=off["Normal"] / n_trips,
        off_attention_per_trip=off["Atenção"] / n_trips,
        off_borderline_per_trip=off["Limítrofe"] / n_trips,
        off_critical_preonset_per_trip=off["C_pre"] / n_trips,
        repeats_in_required_per_trip=rep_req / n_trips,
        redundant_class_per_trip=red / n_trips,
        sar=(np.mean([i["sar12"] > 0.60 for i in ev]) if ev else 0.0),
        dominant_reused_frac=(np.mean([i["dom_reused"] for i in ev]) if ev else 0.0),
        executions_per_episode=comp / len(recs),
        computed_frac=comp / (len(recs) * 96),
        refresh_requests_per_trip=sum(r["forced"] for r in recs) / n_trips,
        forced_not_otherwise_triggered_per_trip=sum(r.get("forced_not_otherwise", r.get("forced_extra", 0)) for r in recs) / n_trips,
    )
    return {k: (None if v is None else float(v)) for k, v in m.items()}, delays, ev


clusters = {a: [] for a in ARMS}
pooled = {a: dict(delays=[], ev=[]) for a in ARMS}
per_recipe = {a: defaultdict(lambda: [0, 0]) for a in ARMS}       # alerts, episodes
misses = {a: defaultdict(int) for a in ARMS}
for run in runs:
    sd = sc1.generate_seed_sc1(run["seed"])               # só para o máximo de p_sim (oráculo)
    pmax = {(e.persona, e.trip, e.slot): (float(e.p_obs[e.onset:].max()) if e.onset >= 0 else None)
            for e in sd.episodes}
    trip_alerts = defaultdict(int)
    for r in run["records"]:
        key = (r["arm"], r["persona"], r["trip"])
        before = trip_alerts[key] + sum(1 for t in r["alerts"] if t < r["match_start"])
        if r["requires"] and not any(r["match_start"] <= t < r["match_end"] for t in r["alerts"]):
            m = misses[r["arm"]]; m["total"] += 1
            if before >= AMAX[r["arm"]]:
                m["orçamento esgotado antes do onset"] += 1
            elif pmax[(r["persona"], r["trip"], r["slot"])] < THETA[r["arm"]]:
                m["p_sim nunca atinge θon no intervalo"] += 1
            else:
                m["outro (guarda ativa herdada, intervalo mínimo, escalonamento ou escore ≠ p_sim)"] += 1
        trip_alerts[key] += len(r["alerts"])
    by = defaultdict(list)
    for r in run["records"]:
        by[(r["arm"], r["persona"])].append(r)
        pr = per_recipe[r["arm"]][r["recipe"]]
        pr[0] += (sum(1 for t in r["alerts"] if t < r["match_start"]) if r["requires"] else len(r["alerts"]))
        pr[1] += 1
    for (arm, persona), recs in by.items():
        m, d, ev = cluster_metrics(recs, run["n_trips"])
        m.update(persona=persona, seed=run["seed"]); clusters[arm].append(m)
        pooled[arm]["delays"] += d; pooled[arm]["ev"] += ev

FIELDS = ["coverage", "coverage_abrupt", "coverage_progressive", "delay_s", "alerts_per_trip",
          "off_required_per_trip", "off_normal_per_trip", "off_attention_per_trip",
          "off_borderline_per_trip", "off_critical_preonset_per_trip",
          "repeats_in_required_per_trip", "redundant_class_per_trip", "sar",
          "dominant_reused_frac", "executions_per_episode", "computed_frac",
          "refresh_requests_per_trip", "forced_not_otherwise_triggered_per_trip"]


def mean_of(arm, f):
    v = [c[f] for c in clusters[arm] if c[f] is not None]
    return float(np.mean(v)) if v else None


def paired(a, b, f):
    rb = {(c["persona"], c["seed"]): c for c in clusters[b]}
    d = [c[f] - rb[(c["persona"], c["seed"])][f] for c in clusters[a]
         if c[f] is not None and rb[(c["persona"], c["seed"])][f] is not None]
    if len(d) < 2:
        return None
    m = float(np.mean(d)); se = float(np.std(d, ddof=1) / math.sqrt(len(d)))
    return dict(n=len(d), mean=m, ci95=[m - 1.96 * se, m + 1.96 * se])


summary = dict(seeds=seeds, n_clusters=len(clusters["A1"]), arms={}, contrasts=[], pooled={},
               per_recipe_off_required_per_100ep={})
for a in ARMS:
    summary["arms"][a] = {f: mean_of(a, f) for f in FIELDS}
    d = pooled[a]["delays"]; ev = pooled[a]["ev"]
    summary["pooled"][a] = dict(
        n_detected=len(d), delay_p50_s=float(np.percentile(d, 50)) if d else None,
        delay_p90_s=float(np.percentile(d, 90)) if d else None,
        n_alerts=len(ev),
        dominant_age_p50_frames=float(np.percentile([i["dom_age"] for i in ev], 50)) if ev else None,
        dominant_age_p90_frames=float(np.percentile([i["dom_age"] for i in ev], 90)) if ev else None,
        last_compute_age_mean_frames=float(np.mean([i["last_compute_age"] for i in ev])) if ev else None,
        window_reused_mean=(float(np.mean([i["window_reused"] for i in ev]))
                            if ev and "window_reused" in ev[0] else None))
    summary["per_recipe_off_required_per_100ep"][a] = {
        rid: round(100 * v[0] / v[1], 2) for rid, v in sorted(per_recipe[a].items())}
summary["misses"] = {a: dict(misses[a]) for a in ARMS}
for a, b, what in CONTRASTS:
    summary["contrasts"].append(dict(contrast=f"{a} − {b}", isolates=what,
                                     diffs={f: paired(a, b, f) for f in FIELDS}))
(OUT / "pilot_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

# ------------------------------------------------------------------ markdown
def fmt(v, nd=3):
    return "—" if v is None else f"{v:.{nd}f}"


LAB = dict(coverage="Cobertura (todos os críticos)", coverage_abrupt="Cobertura — abruptos",
           coverage_progressive="Cobertura — progressivos", delay_s="Atraso entre detectados (s, média por cluster)",
           alerts_per_trip="Carga: alertas/viagem", off_required_per_trip="Alertas fora de eventos requeridos/viagem",
           off_normal_per_trip="  · em Normais", off_attention_per_trip="  · em Atenção",
           off_borderline_per_trip="  · em Limítrofes", off_critical_preonset_per_trip="  · em Críticos antes do onset",
           repeats_in_required_per_trip="Repetições dentro do evento requerido/viagem",
           redundant_class_per_trip="Alertas com classe redundante/viagem",
           sar="SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12)",
           dominant_reused_frac="Fração de alertas cujo valor dominante é reutilizado",
           executions_per_episode="Execuções do detector/episódio (de 96)", computed_frac="Fração de quadros computados",
           refresh_requests_per_trip="Pedidos de recomputação/viagem",
           forced_not_otherwise_triggered_per_trip="Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total)")
md = [f"# SC1 — piloto em desenvolvimento (sementes {seeds[0]}–{seeds[-1]}, {summary['n_clusters']} clusters persona×semente, 20 viagens × 12 episódios por cluster)", "",
      "Configurações congeladas do E10, sem busca. Média por cluster; contrastes pareados com IC 95%.", "",
      "## Por braço", "", "| Medida | " + " | ".join(ARMS) + " |", "|---|" + "---|" * len(ARMS)]
for f in FIELDS:
    md.append(f"| {LAB[f]} | " + " | ".join(fmt(summary['arms'][a][f]) for a in ARMS) + " |")
md += ["", "## Agregado (episódios/alertas reunidos)", "",
       "| Medida | " + " | ".join(ARMS) + " |", "|---|" + "---|" * len(ARMS)]
for k, lab in (("n_detected", "Críticos detectados (n)"), ("delay_p50_s", "Atraso p50 (s)"),
               ("delay_p90_s", "Atraso p90 (s)"), ("n_alerts", "Alertas (n)"),
               ("dominant_age_p50_frames", "Idade do valor dominante no alerta, p50 (quadros)"),
               ("dominant_age_p90_frames", "Idade do valor dominante no alerta, p90 (quadros)"),
               ("last_compute_age_mean_frames", "Idade do último cálculo no alerta, média (quadros)"),
               ("window_reused_mean", "Fração reutilizada na janela W no alerta (A2)")):
    md.append(f"| {lab} | " + " | ".join(fmt(summary['pooled'][a][k], 0 if k.startswith('n_') else 3) for a in ARMS) + " |")
md += ["", "## Contrastes pareados (Δ médio [IC 95%])", ""]
for c in summary["contrasts"]:
    md += [f"### {c['contrast']} — isola: {c['isolates']}", "", "| Medida | Δ | IC 95% |", "|---|---|---|"]
    for f in FIELDS:
        d = c["diffs"][f]
        if d is None:
            continue
        md.append(f"| {LAB[f].strip(' ·')} | {d['mean']:+.3f} | [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] |")
    md.append("")
md += ["## Decomposição das perdas (críticos sem alerta no intervalo requerido; contagens agregadas)", "",
       "Classificação sequencial: orçamento da viagem esgotado antes do onset → p_sim (oráculo) nunca atinge θon "
       "no intervalo → outro.", "", "| Causa | " + " | ".join(ARMS) + " |", "|---|" + "---|" * len(ARMS)]
causes = sorted({c for a in ARMS for c in misses[a] if c != "total"})
for c in ["total"] + causes:
    md.append(f"| {c} | " + " | ".join(str(misses[a].get(c, 0)) for a in ARMS) + " |")
md.append("")
rids = sorted({r for a in ARMS for r in summary["per_recipe_off_required_per_100ep"][a]})
md += ["## Alertas fora de eventos requeridos por receita (por 100 episódios; críticos: só antes do onset)", "",
       "| Receita | " + " | ".join(ARMS) + " |", "|---|" + "---|" * len(ARMS)]
for rid in rids:
    md.append(f"| {rid} | " + " | ".join(fmt(summary['per_recipe_off_required_per_100ep'][a].get(rid), 2) for a in ARMS) + " |")
(OUT / "pilot_summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
