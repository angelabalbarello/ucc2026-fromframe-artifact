"""SC1 — amostra diagnóstica (sementes de DESENVOLVIMENTO; nenhum braço é executado).

Compara, por receita, a situação histórica (E0) e a SC1 em medidas que não dependem
de método: picos/patamares do escore de referência (com exposição da persona), tempo
acima de níveis de previsão simulada, atraso do primeiro cruzamento após o onset
(oráculo, não braço) e separabilidade entre categorias. Gera traços e figuras.

Uso: python -I sc1/diagnostics/difficulty_and_traces.py 201,202
Saídas: sc1/diagnostics/outputs/
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "sc1" / "sim"), str(ROOT / "r1" / "sim"), str(ROOT / "artifact")]
import sc1  # noqa: E402
import scenarios_r1 as R  # noqa: E402

OUT = ROOT / "sc1" / "diagnostics" / "outputs"; OUT.mkdir(parents=True, exist_ok=True)
seeds = [int(s) for s in sys.argv[1].split(",")]
for s in seeds:
    assert s not in sc1.RESERVED_SEEDS
DT = 10.0 / 96
ORDER = ["N01", "N02", "N03", "A01", "A02", "A03", "L01", "L02", "L03"] + [f"C{i:02d}" for i in range(1, 11)]


def collect(gen):
    out = {}
    for seed in seeds:
        for e in gen(seed).episodes:
            out.setdefault(e.recipe, []).append(e)
    return out


def ref_of(e, which):
    return e.ref_persona if which == "SC1" else np.clip(e.latent * __import__("experiments.e10_eaml.scenarios", fromlist=["x"])._personas.PERSONAS[e.persona].risk_mod, 0, 1)


data = {"E0": collect(lambda s: R.generate_seed_r1(s, "E0", keep_latent=True)),
        "SC1": collect(lambda s: sc1.generate_seed_sc1(s, keep=True))}


def q(x):
    return [round(float(np.percentile(x, p)), 3) for p in (10, 50, 90)] if len(x) else None


rows, summary = [], {}
for env, per in data.items():
    summary[env] = {}
    for rid in ORDER:
        eps = per[rid]
        crit = eps[0].categoria == "Critico"
        refp = [ref_of(e, env) for e in eps]
        pk = [r.max() for r in refp]; mean = [r.mean() for r in refp]
        frac55, frac65, lat55, lat65, miss65 = [], [], [], [], 0
        for e in eps:
            p = e.p_obs
            if crit:
                seg = p[e.onset:]
                frac55.append((seg >= 0.55).mean()); frac65.append((seg >= 0.65).mean())
                for thr, lst in ((0.55, lat55), (0.65, lat65)):
                    k = np.argmax(seg >= thr) if (seg >= thr).any() else None
                    if k is None:
                        if thr == 0.65: miss65 += 1
                    else:
                        lst.append(k * DT)
                pre = p[:e.onset]
                frac_pre65 = (pre >= 0.65).mean() if len(pre) else 0.0
            else:
                frac55.append((p >= 0.55).mean()); frac65.append((p >= 0.65).mean())
        d = dict(n=len(eps), ref_peak_persona=q(pk), ref_mean_persona=q(mean),
                 psim_frac_ge055=round(float(np.mean(frac55)), 4), psim_frac_ge065=round(float(np.mean(frac65)), 4),
                 episodes_with_psim_ge065=round(float(np.mean([(e.p_obs >= 0.65).any() for e in eps])), 3))
        if crit:
            d.update(oracle_first_cross_055_s=q(lat55), oracle_first_cross_065_s=q(lat65),
                     never_cross_065=round(miss65 / len(eps), 3))
            if env == "SC1":
                d["frames_ref_saturated"] = round(float(np.mean([(e.sit.reference >= 1.0).mean() for e in eps])), 3)
        summary[env][rid] = d

# DIAGNÓSTICO RETROSPECTIVO DA AMOSTRA: AUC do máximo de p_sim no episódio inteiro
# (usa o episódio completo, depois de terminado). Descreve quanto as categorias se
# sobrepõem em intensidade nesta amostra; NÃO mede detecção causal, que precisa decidir
# no instante t só com o passado, sob atraso, ruído, computação seletiva e orçamento.
def auc(pos, neg):
    pos, neg = np.asarray(pos), np.asarray(neg)
    return float(((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean()))


sep = {}
for env, per in data.items():
    mx = {rid: [e.p_obs.max() for e in per[rid]] for rid in ORDER}
    C = sum((mx[r] for r in ORDER if r[0] == "C"), [])
    sep[env] = {cat: round(auc(C, sum((mx[r] for r in ORDER if r[0] == cat), [])), 4) for cat in "NAL"}
    sep[env]["L02_vs_C"] = round(auc(C, mx["L02"]), 4)
    sep[env]["A_vs_N"] = round(auc(sum((mx[r] for r in ORDER if r[0] == "A"), []),
                                   sum((mx[r] for r in ORDER if r[0] == "N"), [])), 4)
summary["retrospective_sample_auc_episode_max_psim"] = sep
summary["seeds"] = seeds
(OUT / "difficulty_summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")

# tabela comparativa
lines = ["| Receita | Pico ref.·persona E0 (p50) | SC1 (p50) | p_sim≥0.65 (frac. quadros) E0 → SC1 | Episódios com p_sim≥0.65 E0 → SC1 | 1º cruzamento 0.65 após onset (s, p50) E0 → SC1 |",
         "|---|---|---|---|---|---|"]
for rid in ORDER:
    a, b = summary["E0"][rid], summary["SC1"][rid]
    lat = (f"{a['oracle_first_cross_065_s'][1] if a.get('oracle_first_cross_065_s') else '—'} → "
           f"{b['oracle_first_cross_065_s'][1] if b.get('oracle_first_cross_065_s') else '—'}") if rid[0] == "C" else "—"
    lines.append(f"| {rid} | {a['ref_peak_persona'][1]:.2f} | {b['ref_peak_persona'][1]:.2f} | "
                 f"{a['psim_frac_ge065']:.3f} → {b['psim_frac_ge065']:.3f} | "
                 f"{a['episodes_with_psim_ge065']:.2f} → {b['episodes_with_psim_ge065']:.2f} | {lat} |")
(OUT / "difficulty_table.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# traços: um episódio por receita, persona P05 (exposição 1.10), primeira semente
seed0 = seeds[0]
sc = sc1.generate_seed_sc1(seed0, keep=True); e0 = R.generate_seed_r1(seed0, "E0", keep_latent=True)
pick = {}
for a, b in zip(sc.episodes, e0.episodes):
    if a.persona == "P05" and a.recipe not in pick:
        pick[a.recipe] = (a, b)
with open(OUT / f"traces_seed{seed0}_P05.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["recipe", "sc1_category", "t", "behavioral", "context", "reference", "reference_persona",
                "p_sim", "hist_latent_E0", "hist_p_obs_E0", "requires_alert", "match_start", "match_end",
                "event_start", "event_end"])
    for rid in ORDER:
        a, b = pick[rid]; s = a.sit; c = a.comm
        for t in range(96):
            w.writerow([rid, s.sc1_category, t, f"{s.behavioral[t]:.4f}", f"{s.context[t]:.2f}",
                        f"{s.reference[t]:.4f}", f"{a.ref_persona[t]:.4f}", f"{a.p_obs[t]:.4f}",
                        f"{b.latent[t]:.4f}", f"{b.p_obs[t]:.4f}", int(c.requires_alert), c.match_start,
                        c.match_end, s.meta["event_start"], s.meta["event_end"]])

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

fig, axes = plt.subplots(5, 4, figsize=(16, 15), sharex=True, sharey=True)
for ax, rid in zip(axes.ravel(), ORDER):
    a, b = pick[rid]; s = a.sit; t = np.arange(96)
    ax.plot(t, b.latent, color="0.6", lw=1.2, label="E0 latente (hist.)")
    ax.plot(t, s.behavioral, color="tab:blue", lw=1.2, label="SC1 comportamental")
    ax.plot(t, s.reference, color="tab:red", lw=1.6, label="SC1 referência")
    ax.plot(t, a.p_obs, color="tab:green", lw=0.8, alpha=0.7, label="SC1 previsão simulada (P05)")
    if s.meta["event_start"] >= 0:
        ax.axvspan(s.meta["event_start"], s.meta["event_end"] + 1, color="0.9", zorder=0)
    if a.comm.requires_alert:
        ax.axvline(a.comm.match_start, color="k", ls="--", lw=0.8)
    hl = rid in ("L02", "A01", "A02", "A03")
    ax.set_title(f"{rid} · {s.sc1_category}" + ("  ◆" if hl else ""), fontsize=10,
                 color="tab:red" if hl else "k")
    ax.set_ylim(-0.02, 1.05)
axes.ravel()[-1].axis("off")
axes[0, 0].legend(fontsize=7, loc="upper left")
fig.suptitle(f"SC1 — situação, escore de referência e previsão simulada por receita (semente de desenvolvimento {seed0}, persona P05)\n"
             "faixa cinza = segmento comportamental; tracejado = início do intervalo de referência (só críticos); ◆ = destaque; suavização causal",
             fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(OUT / f"curves_all_recipes_seed{seed0}.png", dpi=110)

fig, axes = plt.subplots(1, 4, figsize=(16, 3.6), sharey=True)
for ax, rid in zip(axes, ("L02", "A01", "A02", "A03")):
    a, b = pick[rid]; s = a.sit; t = np.arange(96)
    ax.plot(t, b.latent, color="0.5", lw=1.5, label="E0 (histórico)")
    ax.plot(t, s.reference, color="tab:red", lw=1.8, label="SC1 referência")
    ax.plot(t, s.context + 0.05 * 0, color="tab:orange", lw=1, ls=":", label="contexto")
    if s.meta["event_start"] >= 0:
        ax.axvspan(s.meta["event_start"], s.meta["event_end"] + 1, color="0.9", zorder=0)
    ax.set_title(f"{rid} · {s.sc1_category}"); ax.set_ylim(-0.02, 0.85); ax.set_xlabel("quadro")
axes[0].legend(fontsize=8); axes[0].set_ylabel("escore (sem persona)")
fig.tight_layout(); fig.savefig(OUT / f"highlight_L02_A01-A03_seed{seed0}.png", dpi=110)
print("\n".join(lines)); print(json.dumps(sep, indent=1))
