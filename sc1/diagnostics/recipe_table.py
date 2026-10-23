"""SC1 — tabela das 19 receitas, gerada a partir das definições (histórica e SC1).
Uso: python -I sc1/diagnostics/recipe_table.py  -> sc1/docs/SC1_RECIPES.{md,csv}"""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "sc1" / "sim"))
import sc1  # noqa: E402

T = sc1.S.WINDOW_T
DT = 10.0 / T
CTX_NAMES = {"is_raining": "chuva", "is_night": "noite"}


def layout(seq):
    """Reproduz o reescalonamento histórico das durações para T quadros."""
    scale = T / sum(d for _, d, _ in seq)
    blocks, n = [], 0
    for name, dur, kw in seq:
        k = 0
        for _ in range(max(1, int(round(dur * scale)))):
            if n >= T:
                break
            n += 1; k += 1
        blocks.append((name, k, kw))
    if n < T:                                       # repetição do último quadro
        name, k, kw = blocks[-1]; blocks[-1] = (name, k + T - n, kw)
    return blocks


def ctx_of(kw):
    c = [CTX_NAMES[k] for k in ("is_raining", "is_night") if kw.get(k)]
    if kw.get("traffic") == "congestionado":
        c.append("trânsito congestionado")
    return c


def ctx_value(kw):
    v = 0.0
    if kw.get("is_raining"): v += 0.10
    if kw.get("is_night"): v += 0.07
    if kw.get("traffic") == "congestionado": v += 0.12
    return round(v, 2)


ORDER = ["N01", "N02", "N03", "A01", "A02", "A03", "L01", "L02", "L03",
         "C01", "C02", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10"]
SHAPE_PT = {"bump": "seno (sobe e desce no segmento)",
            "pulse": "pulso: sobe em max(5, L/4) quadros e cai até 0.2 no fim do segmento",
            "sine_spike": "seno + degrau final de +0.15 nos últimos max(3, L/15) quadros",
            "progressive": "progressivo: latente → transição → rampa → platô → decaimento (sorteados)"}
HIST_FLOOR = {"low_bump": "max(0.35, alvo+0.05)", "peak_then_drop": "max(0.75, alvo+0.05)",
              "sine_then_spike": "max(0.7, alvo) (+0.15 no degrau)", "flat_low": "0.8·alvo, só em segmentos",
              "critical_progressive": "U(max(0.78, alvo−0.08), max(0.95, alvo))"}

rows = []
for rid in ORDER:
    h = sc1.HIST_RECIPES[rid]; p = sc1.SC1_RECIPES[rid]["event"]
    bl = layout(h["sequence"])
    onset = None; dur = 0; t = 0
    for name, k, kw in bl:
        if name != "ESTADO_NORMAL":
            if onset is None:
                onset = t
            dur += k
        t += k
    states = " → ".join(f"{n.replace('ESTADO_', '').lower()} {k}q" for n, k, _ in bl)
    ctxs = []
    for name, k, kw in bl:
        c = ctx_of(kw)
        ctxs.append(("+".join(c) if c else "nenhum") + f" ({ctx_value(kw):+.2f})")
    ctx_txt = ctxs[0] if len(set(ctxs)) == 1 else " → ".join(ctxs)
    hcurve = "critical_progressive" if (h["categoria"] == "Critico" and h.get("progressive")) else h["curve"]
    if p is None:
        hist_real = "0.05 (sem segmento: curva não aplicada)"
        sc1_peak = "—"; shape = "sem evento; patamar = base + contexto"
    elif p["shape"] == "progressive":
        hist_real = f"U({max(0.78, h['risk_target'] - 0.08):.2f}, {min(1.0, max(0.95, h['risk_target'])):.2f})"
        sc1_peak = f"U({p['peak_lo']:.2f}, {p['peak_hi']:.2f})"; shape = SHAPE_PT["progressive"]
    else:
        L = dur
        hv = float(np.max(np.clip(sc1._HIST_CURVE(hcurve, L, h["risk_target"]), 0, 1)))
        hist_real = f"{hv:.2f}"
        sc1_peak = f"{p['peak']:.2f}" + (f" (+{p['spike']:.2f} degrau)" if p["shape"] == "sine_spike" else "")
        shape = SHAPE_PT[p["shape"]]
    req = h["categoria"] == "Critico"
    diff = []
    if rid == "L02":
        diff.append("pico 0.75→0.40 (piso histórico removido; convenção alvo+0.05 de L01/L03)")
    if p is None and h["categoria"] == "Atencao":
        diff.append(f"alvo histórico {h['risk_target']:.2f} sem efeito → patamar contextual base+contexto")
    if any(ctx_value(kw) for _, _, kw in bl):
        diff.append("contexto passa a entrar no escore (antes descartado)")
    if any(kw.get("seatbelt_ok") is False for _, _, kw in bl):
        diff.append("termo de cinto (+0.30) excluído (escopo)")
    rows.append(dict(
        ID=rid, descricao=h["nome"], categoria_hist=h["categoria"],
        categoria_SC1=sc1.SC1_CATEGORY[h["categoria"]], base=sc1.BASE_LEVEL,
        alvo_hist=h["risk_target"], familia_hist=hcurve, pico_hist_realizado=hist_real,
        pico_SC1=sc1_peak, contexto=ctx_txt, incorporacao_contexto="aditivo por quadro, uma vez, após a suavização",
        estados=states, onset_q=onset if onset is not None else "—",
        onset_s=f"{onset * DT:.2f}" if onset is not None else "—",
        duracao_evento_q=dur if dur else "—", formato=shape,
        aviso_requerido="sim" if req else "não",
        intervalo_referencia=f"[onset, fim do episódio) = [{onset}, {T})" if req else "—",
        diferencas_vs_historico="; ".join(diff) if diff else "nenhuma"))

out = ROOT / "sc1" / "docs"
with open(out / "SC1_RECIPES.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
cols = ["ID", "descricao", "categoria_hist", "categoria_SC1", "base", "alvo_hist", "pico_hist_realizado",
        "pico_SC1", "contexto", "estados", "onset_q", "duracao_evento_q", "formato", "aviso_requerido",
        "intervalo_referencia", "diferencas_vs_historico"]
head = ["ID", "Descrição (histórica)", "Cat. hist.", "Cat. SC1", "Base", "Alvo hist.", "Pico hist. realizado",
        "Pico SC1 (comport.)", "Contexto (+valor)", "Estados (quadros)", "Onset (q)", "Duração evento (q)",
        "Formato", "Aviso", "Intervalo de referência", "Diferenças vs. histórico"]
md = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
for r in rows:
    md.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
(out / "SC1_RECIPES.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
