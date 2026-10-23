"""EV1 — seleção pré-registrada (EV1_PROTOCOL.md §6), só com as sementes 12001–12010.

Regra, para cada família f e orçamento B:
  1. viável  ⇔  U90(alertas/viagem) ≤ B  e  SAR agregado ≤ 0.05;
  2. sem viável → registra "nenhum candidato viável" (nenhuma regra é relaxada);
  3. cov* = maior cobertura entre viáveis; candidatos: cobertura ≥ cov* − 0.01;
  4. d* = menor atraso médio entre os candidatos; mantém atraso ≤ d* + 0.05 s;
  5. desempate: menor alertas fora de eventos requeridos/viagem → menos execuções por
     episódio → menor cfg_id.
B primário 2.5; sensibilidade B ∈ {2.00, 2.25, 2.50, 2.75, 3.00}.

Uso: python -I ev1/src/select_configs.py
Saídas: ev1/outputs/search/{config_summary.csv, selection.json, selection.md, tradeoff_*.png}
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid  # noqa: E402
import metrics  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ev1" / "outputs" / "search"
B_PRIMARY = 2.5
B_SENS = (2.00, 2.25, 2.50, 2.75, 3.00)
SAR_MAX = 0.05
COV_MARGIN = 0.01
DELAY_MARGIN = 0.05


def load():
    per = defaultdict(list); cfg = {}; runtime = defaultdict(float)
    for ln in (OUT / "search_log.jsonl").read_text(encoding="utf-8").splitlines():
        d = json.loads(ln)
        assert d["seed"] in grid.DEV_SEEDS
        per[d["cfg_id"]].append(d); cfg[d["cfg_id"]] = (d["family"], d["cfg"])
        runtime[d["family"]] += d["runtime_s"]
    summ = {}
    for cid, rows in per.items():
        seeds = sorted(r["seed"] for r in rows)
        assert seeds == list(grid.DEV_SEEDS), (cid, seeds)
        cl = [c for r in rows for c in r["clusters"]]
        s = metrics.summarize(cl); s.update(cfg_id=cid, family=cfg[cid][0], **{"cfg." + k: v for k, v in cfg[cid][1].items()})
        summ[cid] = s
    for f in "SFM":
        assert sum(1 for s in summ.values() if s["family"] == f) == len(grid.configs(f)), f
    return summ, dict(runtime)


def select(summ, family, B):
    rows = [s for s in summ.values() if s["family"] == family]
    feas_budget = [s for s in rows if s["alerts_per_trip_u90"] <= B]
    feas = [s for s in feas_budget if s["sar"] <= SAR_MAX]
    info = dict(B=B, family=family, n_configs=len(rows), n_budget_ok=len(feas_budget),
                n_sar_ok=sum(1 for s in rows if s["sar"] <= SAR_MAX), n_feasible=len(feas))
    if not feas:
        info.update(selected=None, reason="nenhum candidato viável")
        return info
    cstar = max(s["coverage"] for s in feas)
    cand = [s for s in feas if s["coverage"] >= cstar - COV_MARGIN]
    dstar = min(s["delay_s"] for s in cand)
    cand = [s for s in cand if s["delay_s"] <= dstar + DELAY_MARGIN]
    cand.sort(key=lambda s: (s["off_required_per_trip"], s["executions_per_episode"], s["cfg_id"]))
    sel = cand[0]
    info.update(selected=sel["cfg_id"], coverage_best_feasible=cstar, n_candidates_final=len(cand),
                summary=sel)
    return info


def pareto(rows, x, y, maximize_y):
    pts = sorted(rows, key=lambda s: (s[x], -s[y] if maximize_y else s[y]))
    front, best = [], -np.inf if maximize_y else np.inf
    for s in pts:
        v = s[y]
        if (maximize_y and v > best) or (not maximize_y and v < best):
            front.append(s); best = v
    return front


def main():
    summ, runtime = load()
    keys = sorted({k for s in summ.values() for k in s if not k.endswith("_ci95")})
    with open(OUT / "config_summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator="\n"); w.writeheader()
        for cid in sorted(summ):
            w.writerow({k: summ[cid].get(k) for k in keys})
    sel = {f"{f}@{B:.2f}": select(summ, f, B) for f in "SFM" for B in B_SENS}
    curve = {f: [] for f in "SFM"}
    for B in np.round(np.arange(2.0, 3.0001, 0.05), 2):
        for f in "SFM":
            r = select(summ, f, float(B))
            curve[f].append(dict(B=float(B), selected=r["selected"],
                                 coverage=r["summary"]["coverage"] if r["selected"] else None,
                                 delay_s=r["summary"]["delay_s"] if r["selected"] else None,
                                 off_required=r["summary"]["off_required_per_trip"] if r["selected"] else None))
    out = dict(rule=dict(B_primary=B_PRIMARY, B_sensitivity=B_SENS, SAR_max=SAR_MAX,
                         coverage_margin=COV_MARGIN, delay_margin_s=DELAY_MARGIN),
               cpu_seconds_by_family=runtime, selections=sel, budget_curve=curve)
    (OUT / "selection.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    md = ["# EV1 — seleção nas sementes de desenvolvimento 12001–12010", "",
          f"Regra pré-registrada: viável ⇔ U90(alertas/viagem) ≤ B e SAR ≤ {SAR_MAX}; maior cobertura "
          f"(margem {COV_MARGIN}); menor atraso (margem {DELAY_MARGIN} s); menos alertas fora de eventos "
          "requeridos; menos execuções; menor cfg_id.", "",
          "CPU da busca por família (s): " + ", ".join(f"{k} {v:.0f}" for k, v in sorted(runtime.items())), "",
          "| Família | B | Configs | Orçamento ok | SAR ok | Viáveis | Selecionada | Cobertura | Atraso (s) | Alertas/viagem (U90) | Fora de req./viagem | Execuções/ep. |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in sel.items():
        s = r.get("summary")
        md.append(f"| {r['family']} | {r['B']:.2f} | {r['n_configs']} | {r['n_budget_ok']} | {r['n_sar_ok']} | "
                  f"{r['n_feasible']} | {r['selected'] or '— (nenhum viável)'} | "
                  + (f"{s['coverage']:.3f} | {s['delay_s']:.3f} | {s['alerts_per_trip']:.3f} ({s['alerts_per_trip_u90']:.3f}) | "
                     f"{s['off_required_per_trip']:.3f} | {s['executions_per_episode']:.1f} |" if s else "— | — | — | — | — |"))
    md += ["", "Configurações selecionadas:", ""]
    for k, r in sel.items():
        if r["selected"]:
            s = r["summary"]
            md.append(f"- {k}: {r['selected']} — " + ", ".join(f"{c[4:]}={s[c]}" for c in sorted(s) if c.startswith("cfg.")))
    (OUT / "selection.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    plots(summ, curve)
    print("\n".join(md))


def plots(summ, curve):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"S": "#4C72B0", "F": "#DD8452", "M": "#55A868"}
    name = {"S": "S — salvaguarda simples", "F": "F — salvaguarda com frescor", "M": "M — mediação"}
    panels = [("coverage", True, "Cobertura dos críticos"), ("delay_s", False, "Atraso entre detectados (s)"),
              ("off_required_per_trip", False, "Alertas fora de eventos requeridos/viagem"),
              ("executions_per_episode", False, "Execuções do detector/episódio")]
    fig, axes = plt.subplots(2, 2, figsize=(13, 9.5))
    for ax, (y, mx, lab) in zip(axes.ravel(), panels):
        for f in "SFM":
            rows = [s for s in summ.values() if s["family"] == f and s[y] is not None]
            ax.scatter([s["alerts_per_trip"] for s in rows], [s[y] for s in rows], s=9, alpha=0.25, color=col[f])
            fr = pareto(rows, "alerts_per_trip", y, mx)
            ax.plot([s["alerts_per_trip"] for s in fr], [s[y] for s in fr], "-o", ms=3, color=col[f], label=name[f])
        ax.axvline(2.5, color="k", ls="--", lw=0.8); ax.axvspan(2.0, 3.0, color="0.92", zorder=0)
        ax.set_xlabel("Alertas/viagem (média por cluster)"); ax.set_ylabel(lab); ax.grid(alpha=0.3)
    axes[0, 0].legend(fontsize=8)
    fig.suptitle("EV1 — curvas de compromisso nas sementes de desenvolvimento (144 configurações por família; "
                 "linha = fronteira de Pareto; faixa = B entre 2 e 3; tracejado = B = 2.5)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(OUT / "tradeoff_dev.png", dpi=120)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    for ax, (y, lab) in zip(axes, (("coverage", "Cobertura da selecionada"), ("delay_s", "Atraso da selecionada (s)"),
                                   ("off_required", "Fora de req./viagem da selecionada"))):
        for f in "SFM":
            pts = [(c["B"], c[y]) for c in curve[f] if c[y] is not None]
            if pts:
                ax.plot(*zip(*pts), "-o", ms=3, color=col[f], label=name[f])
        ax.axvline(2.5, color="k", ls="--", lw=0.8); ax.set_xlabel("Orçamento B (U90 de alertas/viagem)")
        ax.set_ylabel(lab); ax.grid(alpha=0.3)
    axes[0].legend(fontsize=8)
    fig.suptitle("EV1 — sensibilidade da seleção ao orçamento B (desenvolvimento; ausência de ponto = nenhum viável)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(OUT / "budget_sensitivity_dev.png", dpi=120)


if __name__ == "__main__":
    main()
