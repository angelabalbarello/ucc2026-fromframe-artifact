"""R1 diagnostico do contrato (somente leitura). Replica scenarios.generate_seed para
uma semente de DESENVOLVIMENTO e mede, por receita: curva limpa, saida contextualizada,
segmentos de evento, onset, contexto e atributos. Uso: python -I contract_diagnostics.py <artifact> <out.json> [seed]"""
import json, sys, random as _random
from pathlib import Path
import numpy as np
A = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(A))
from experiments.e10_eaml import scenarios as S
from experiments.k1_generator_correction import genswitch as G
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 201
res = {}
for scen in ("v7", "v7_1"):
    G.use(scen); gen = S._gen
    root = np.random.SeedSequence(seed); ss_recipe, ss_gen, ss_obs, ss_resp = root.spawn(4)
    rr = np.random.default_rng(ss_recipe)
    gs = np.random.default_rng(ss_gen).integers(0, 2**31 - 1, size=10_000_000)
    idx = 0; per = {}
    for persona in S.ALL_PERSONAS:
        rm = S._personas.PERSONAS[persona].risk_mod
        for trip in range(20):
            order = list(S.TRIP_SLOTS); rr.shuffle(order)
            for slot, cat in enumerate(order):
                rec = S.SLOT_POOLS[cat][int(rr.integers(0, len(S.SLOT_POOLS[cat])))]
                c = int(gs[idx]); idx += 1; np.random.seed(c); _random.seed(c)
                X, Y, yc, yo, meta = gen.generate_episode(rec, S.RECIPES_ALL, window=S.WINDOW_T, SENSOR_LEVEL=S.SENSOR_LEVEL)
                yc = np.asarray(yc, float); yo = np.asarray(yo, float)
                ctx = np.array([gen.context_risk_boost(X[t], S.SENSOR_LEVEL) for t in range(len(X))])
                d = per.setdefault(rec, {k: [] for k in ("yc_peak","yc_mean","yo_peak","yo_mean","ctx_mean","onset","seg_len","ptrue_peak","Y","regime","yo_minus_yc_mean_in_seg","yo_minus_yc_mean_out")})
                d["yc_peak"].append(yc.max()); d["yc_mean"].append(yc.mean())
                d["yo_peak"].append(yo.max()); d["yo_mean"].append(yo.mean()); d["ctx_mean"].append(ctx.mean())
                es, ee = meta.get("event_start", -1), meta.get("event_end", -1)
                d["onset"].append(es); d["seg_len"].append((ee - es + 1) if es >= 0 else 0)
                d["ptrue_peak"].append(min(1.0, yc.max() * rm))
                d["Y"].append(float(np.asarray(Y).ravel()[0]) if np.ndim(Y) else float(Y))
                d["regime"].append(meta.get("regime"))
                m = np.zeros(len(yc), bool)
                if es >= 0: m[es:ee + 1] = True
                d["yo_minus_yc_mean_in_seg"].append(float((yo - yc)[m].mean()) if m.any() else None)
                d["yo_minus_yc_mean_out"].append(float((yo - yc)[~m].mean()) if (~m).any() else None)
    out = {}
    for rec, d in sorted(per.items()):
        f = lambda k: [x for x in d[k] if x is not None]
        q = lambda k: [round(float(np.percentile(f(k), p)), 3) for p in (10, 50, 90)] if f(k) else None
        spec = S.RECIPES_ALL[rec]
        out[rec] = dict(categoria=spec["categoria"], risk_target=spec["risk_target"], curve=spec.get("curve"),
                        progressive=bool(spec.get("progressive")), n=len(d["yc_peak"]),
                        yc_peak=q("yc_peak"), yc_mean=q("yc_mean"), yo_peak=q("yo_peak"), yo_mean=q("yo_mean"),
                        ctx_mean=q("ctx_mean"), onset=q("onset"), seg_len=q("seg_len"), ptrue_peak=q("ptrue_peak"),
                        Y_episode_label=sorted(set(round(y, 3) for y in d["Y"]))[:5],
                        yo_minus_yc_in_seg=q("yo_minus_yc_mean_in_seg"), yo_minus_yc_out=q("yo_minus_yc_mean_out"),
                        regimes={r: d["regime"].count(r) for r in set(d["regime"])})
    res[scen] = out
G.use("v7")
Path(sys.argv[2]).write_text(json.dumps(res, indent=1), encoding="utf-8")
print("ok")
