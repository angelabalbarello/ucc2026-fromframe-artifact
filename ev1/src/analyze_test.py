"""EV1 — análise do teste final (pré-registrada; congelada com o teste).
Uso: python -I ev1/src/analyze_test.py
Saídas: ev1/outputs/test/{test_summary.json, test_results.md, test_primary.png, test_budget.png}
"""
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid  # noqa: E402
import metrics  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ev1" / "outputs" / "test"
SAR_MAX = 0.05
NI_COV, NI_DELAY = -0.02, 0.25
FIELDS = ["coverage", "coverage_abrupt", "coverage_progressive", "delay_s", "alerts_per_trip",
          "off_required_per_trip", "off_normal_per_trip", "off_attention_per_trip", "off_borderline_per_trip",
          "off_critical_preonset_per_trip", "repeats_in_required_per_trip", "redundant_class_per_trip",
          "executions_per_episode", "forced_requests_per_trip", "forced_not_otherwise_per_trip"]
LAB = dict(coverage="Cobertura", coverage_abrupt="Cobertura — abruptos", coverage_progressive="Cobertura — progressivos",
           delay_s="Atraso entre detectados (s)", alerts_per_trip="Carga (alertas/viagem)",
           off_required_per_trip="Fora de eventos requeridos/viagem", off_normal_per_trip="  · Normais",
           off_attention_per_trip="  · Atenção", off_borderline_per_trip="  · Limítrofes",
           off_critical_preonset_per_trip="  · Críticos antes do onset",
           repeats_in_required_per_trip="Repetições no evento requerido/viagem",
           redundant_class_per_trip="Redundância por classe/viagem", executions_per_episode="Execuções/episódio (custo total)",
           forced_requests_per_trip="Pedidos de recomputação/viagem",
           forced_not_otherwise_per_trip="Execuções forçadas em quadros que o MHEG não teria computado/viagem")


def main():
    lock = json.loads((OUT / "TEST_LOCK").read_text(encoding="utf-8"))
    runs = {r["run_id"]: r for r in lock["runs"]}
    clusters = defaultdict(list); delays = defaultdict(list); dom_age = defaultdict(list)
    recipe_off = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    seeds = []
    for s in grid.TEST_SEEDS:
        with gzip.open(OUT / f"records_{s}.json.gz", "rt", encoding="utf-8") as f:
            d = json.load(f)
        seeds.append(s)
        for rid, recs in d["runs"].items():
            clusters[rid] += metrics.clusters_of(recs, s, d["n_trips"])
            for r in recs:
                for (_, _, age, _) in r["ev"]:
                    dom_age[rid].append(age)
                if r["requires"]:
                    ins = [t for t in r["alerts"] if r["match_start"] <= t < r["match_end"]]
                    if ins:
                        delays[rid].append((ins[0] - r["onset"]) * metrics.DT)
                    n_off = sum(1 for t in r["alerts"] if t < r["match_start"])
                else:
                    n_off = len(r["alerts"])
                ro = recipe_off[rid][r["recipe"]]; ro[0] += n_off; ro[1] += 1
    assert seeds == list(grid.TEST_SEEDS)
    summ = {}
    for rid in runs:
        s = metrics.summarize(clusters[rid])
        s.update(delay_p50=float(np.percentile(delays[rid], 50)) if delays[rid] else None,
                 delay_p90=float(np.percentile(delays[rid], 90)) if delays[rid] else None,
                 dom_age_p90=float(np.percentile(dom_age[rid], 90)) if dom_age[rid] else None,
                 off_by_recipe_per_100ep={k: round(100 * v[0] / v[1], 2) for k, v in sorted(recipe_off[rid].items())})
        summ[rid] = s
    sel = json.loads((ROOT / "ev1/outputs/search/selection.json").read_text(encoding="utf-8"))["selections"]
    verdicts = {}
    for key, r in sel.items():
        if not r["selected"]:
            verdicts[key] = dict(selected=None, verdict="nenhum candidato viável no desenvolvimento")
            continue
        s = summ[r["selected"]]
        ok_b = s["alerts_per_trip_u90"] <= r["B"]; ok_s = s["sar"] <= SAR_MAX
        verdicts[key] = dict(selected=r["selected"], B=r["B"], u90=s["alerts_per_trip_u90"], sar=s["sar"],
                             budget_ok=ok_b, sar_ok=ok_s, viable_on_test=bool(ok_b and ok_s),
                             dev_coverage=r["summary"]["coverage"], test_coverage=s["coverage"],
                             dev_delay=r["summary"]["delay_s"], test_delay=s["delay_s"])
    prim = {f: sel[f"{f}@2.50"]["selected"] for f in "SFM"}
    contrasts = []
    pairs = [("M", "S"), ("M", "F"), ("F", "S")]
    for a, b in pairs:
        if prim[a] and prim[b]:
            contrasts.append(dict(contrast=f"{prim[a]} ({a}) − {prim[b]} ({b})",
                                  diffs={f: metrics.paired(clusters[prim[a]], clusters[prim[b]], f) for f in FIELDS}))
    for f in "SFM":
        if prim[f]:
            contrasts.append(dict(contrast=f"{prim[f]} ({f}) − {prim[f]}-all (todos os quadros)",
                                  diffs={g: metrics.paired(clusters[prim[f]], clusters[prim[f] + '-all'], g) for g in FIELDS}))
    for c in contrasts:
        cv, dl = c["diffs"]["coverage"], c["diffs"]["delay_s"]
        c["reading"] = dict(
            coverage_noninferior_at_minus_0_02=(cv["ci95"][0] >= NI_COV) if cv else None,
            coverage_difference=(cv["ci95"][0] > 0 or cv["ci95"][1] < 0) if cv else None,
            delay_noninferior_at_plus_0_25s=(dl["ci95"][1] <= NI_DELAY) if dl else None,
            delay_difference=(dl["ci95"][0] > 0 or dl["ci95"][1] < 0) if dl else None)
    out = dict(seeds=seeds, n_clusters=len(clusters[next(iter(runs))]), runs=runs, summary=summ,
               verdicts=verdicts, primary=prim, contrasts=contrasts,
               margins=dict(coverage=NI_COV, delay_s=NI_DELAY, sar_max=SAR_MAX))
    (OUT / "test_summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    write_md(out); plots(out)


def f3(v, nd=3):
    return "—" if v is None else f"{v:.{nd}f}"


def write_md(o):
    S = o["summary"]; P = o["primary"]
    cols = [P[f] for f in "SFM" if P[f]] + [P[f] + "-all" for f in "SFM" if P[f]]
    md = [f"# EV1 — Teste final (sementes {o['seeds'][0]}–{o['seeds'][-1]}, {o['n_clusters']} clusters; execução única)", "",
          "## Vereditos (viável no teste ⇔ U90(alertas/viagem) ≤ B e SAR ≤ 0.05)", "",
          "| Família@B | Selecionada (dev) | U90 carga | SAR | Orçamento | SAR ok | Viável no teste | Cobertura dev → teste | Atraso dev → teste (s) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, v in o["verdicts"].items():
        if not v["selected"]:
            md.append(f"| {k} | — | — | — | — | — | {v['verdict']} | — | — |"); continue
        md.append(f"| {k} | {v['selected']} | {v['u90']:.3f} | {v['sar']:.3f} | {'sim' if v['budget_ok'] else 'NÃO'} | "
                  f"{'sim' if v['sar_ok'] else 'NÃO'} | **{'sim' if v['viable_on_test'] else 'não'}** | "
                  f"{v['dev_coverage']:.3f} → {v['test_coverage']:.3f} | {v['dev_delay']:.3f} → {v['test_delay']:.3f} |")
    md += ["", "## Selecionadas com B = 2.5 e contrapartes com todos os quadros (média por cluster [IC 95%])", "",
           "| Medida | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for f in FIELDS:
        cells = []
        for c in cols:
            v = S[c].get(f); ci = S[c].get(f + "_ci95")
            cells.append("—" if v is None else (f"{v:.3f} [{ci[0]:.3f}, {ci[1]:.3f}]" if ci else f"{v:.3f}"))
        md.append(f"| {LAB[f]} | " + " | ".join(cells) + " |")
    for k, lab in (("alerts_per_trip_u90", "U90 da carga"), ("sar", "SAR"), ("dominant_reused_frac", "Alertas com valor dominante reutilizado"),
                   ("dom_age_p90", "Idade p90 do valor dominante (quadros)"), ("delay_p50", "Atraso p50 (s, agregado)"),
                   ("delay_p90", "Atraso p90 (s, agregado)"), ("n_detected", "Críticos detectados"), ("n_required", "Críticos"),
                   ("n_alerts", "Alertas")):
        md.append(f"| {lab} | " + " | ".join(f3(S[c].get(k), 0 if k.startswith('n_') else 3) for c in cols) + " |")
    md += ["", "## Contrastes pareados (Δ [IC 95%])", "",
           f"Leitura pré-declarada: diferença só se o IC exclui 0; não inferioridade com margens {NI_COV} (cobertura) e +{NI_DELAY} s (atraso).", ""]
    for c in o["contrasts"]:
        rd = c["reading"]
        md += [f"### {c['contrast']}", "",
               f"Cobertura: diferença={rd['coverage_difference']}, não inferior (−0.02)={rd['coverage_noninferior_at_minus_0_02']}; "
               f"atraso: diferença={rd['delay_difference']}, não inferior (+0.25 s)={rd['delay_noninferior_at_plus_0_25s']}.", "",
               "| Medida | Δ | IC 95% |", "|---|---|---|"]
        for f in FIELDS:
            d = c["diffs"][f]
            if d:
                md.append(f"| {LAB[f].strip(' ·')} | {d['mean']:+.3f} | [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] |")
        md.append("")
    md += ["## Todas as configurações executadas no teste", "",
           "| Execução | Selecionada para | Cobertura | Atraso (s) | Carga (U90) | Fora de req./viagem | SAR | Execuções/ep. |",
           "|---|---|---|---|---|---|---|---|"]
    for rid, r in o["runs"].items():
        s = S[rid]
        md.append(f"| {rid} | {'; '.join(r['selected_for'])} | {f3(s['coverage'])} | {f3(s['delay_s'])} | "
                  f"{s['alerts_per_trip']:.3f} ({s['alerts_per_trip_u90']:.3f}) | {s['off_required_per_trip']:.3f} | {s['sar']:.3f} | {s['executions_per_episode']:.1f} |")
    md += ["", "## Alertas fora de eventos requeridos por receita (por 100 episódios), selecionadas B = 2.5", "",
           "| Receita | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    rec = sorted({k for c in cols for k in S[c]["off_by_recipe_per_100ep"]})
    for k in rec:
        vals = [S[c]["off_by_recipe_per_100ep"].get(k, 0) for c in cols]
        if any(vals):
            md.append(f"| {k} | " + " | ".join(f"{v:.2f}" for v in vals) + " |")
    md.append("(receitas omitidas: zero em todas as colunas)")
    (OUT / "test_results.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def plots(o):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    S = o["summary"]; P = o["primary"]
    col = {"S": "#4C72B0", "F": "#DD8452", "M": "#55A868"}
    fams = [f for f in "SFM" if P[f]]
    met = ["coverage", "delay_s", "alerts_per_trip", "off_required_per_trip", "repeats_in_required_per_trip", "executions_per_episode"]
    fig, axes = plt.subplots(2, 3, figsize=(14, 7.5))
    for ax, m in zip(axes.ravel(), met):
        for i, f in enumerate(fams):
            for j, rid in enumerate((P[f], P[f] + "-all")):
                v = S[rid][m]; ci = S[rid].get(m + "_ci95")
                x = i + (0.18 if j else -0.18)
                ax.errorbar([x], [v], yerr=[[v - ci[0]], [ci[1] - v]] if ci else None, fmt="o" if j == 0 else "s",
                            color=col[f], mfc=col[f] if j == 0 else "white", capsize=3)
        ax.set_xticks(range(len(fams))); ax.set_xticklabels([f"{f}\n{P[f]}" for f in fams])
        ax.set_title(LAB[m], fontsize=9); ax.grid(alpha=0.3)
        if m == "alerts_per_trip":
            ax.axhline(2.5, color="k", ls="--", lw=0.8)
    fig.suptitle("EV1 — teste final: selecionadas com B = 2.5 (●) e contrapartes com todos os quadros (□); IC 95% entre clusters", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(OUT / "test_primary.png", dpi=120)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    for ax, m in zip(axes, ("coverage", "delay_s", "off_required_per_trip")):
        for f in "SFM":
            pts = []
            for k, v in o["verdicts"].items():
                if k.startswith(f + "@") and v["selected"]:
                    s = S[v["selected"]]; pts.append((s["alerts_per_trip"], s[m], v["viable_on_test"]))
            pts = sorted(set(pts))
            if pts:
                ax.plot([p[0] for p in pts], [p[1] for p in pts], "-", color=col[f], label=f)
                for p in pts:
                    ax.plot(p[0], p[1], "o", color=col[f], mfc=col[f] if p[2] else "white")
        ax.axvline(2.5, color="k", ls="--", lw=0.8); ax.set_xlabel("Carga no teste (alertas/viagem)")
        ax.set_title(LAB[m], fontsize=9); ax.grid(alpha=0.3)
    axes[0].legend(title="família (● viável no teste, ○ não)", fontsize=8)
    fig.suptitle("EV1 — teste final: configurações selecionadas para B = 2.00…3.00", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(OUT / "test_budget.png", dpi=120)


if __name__ == "__main__":
    main()
