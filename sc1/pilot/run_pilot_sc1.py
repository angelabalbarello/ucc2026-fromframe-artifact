"""SC1 — piloto pequeno nas sementes de DESENVOLVIMENTO (sem busca de configurações).

Braços (mesmo fluxo SC1, mesma regra de resposta, mesmas sementes e personas):
  REF    referência simples: p_sim computado em TODOS os quadros; limiar por quadro
         θon=0.55 com a guarda de evento de A1 (mesmos parâmetros, relógio por quadro).
  A1     congelado (E10/C8): MHEG + mesma guarda de REF sobre o último p computado.
  A2     congelado (E10/G0.65-A4): MHEG + OSSL + EAML (W=8, R_E) + EGS; relógio da
         guarda avança só quando a EAML chega à guarda (como no artefato).
Braços de condição equivalente (para declarar o que cada contraste isola):
  A2-all A2 com computação em todos os quadros (MHEG substituído por "sempre computa").
         A2 − A2-all isola a computação seletiva dentro de A2, como A1 − REF isola em A1.
  A2T    A2 com o relógio da guarda avançando em todo quadro (TickingGuard do E11).
         A2T − A2 isola a diferença de relógio entre as guardas de A1 e A2.
  REF-G2 e A1-G2  REF e A1 com os parâmetros da guarda congelada de A2 (θon 0.65, θoff 0.62,
         A_max 4, demais iguais), relógio por quadro. Não é busca: é a igualação dos
         parâmetros de guarda, copiados da configuração congelada de A2 antes de qualquer
         resultado. A2T − A1-G2 difere só no escore de decisão (R_E sobre W=8 com OSSL,
         recomputação forçada e retenção por qualidade) — mesma guarda, relógio e MHEG.
  A2T-G1 igualação no sentido inverso: A2T com os parâmetros da guarda de A1 (θon 0.55,
         θoff 0.52, A_max 3). Como A1 também usa relógio por quadro, A2T-G1 − A1 difere
         só no escore de decisão (mesma guarda, relógio e MHEG).

Configurações: as congeladas do E10 (spec_e10.json), sem alteração. τΔ/τH do MHEG
foram calibrados no E0 histórico e NÃO foram recalibrados para o SC1.

Uso: python -I sc1/pilot/run_pilot_sc1.py 12001,12002,12003,12004,12005
Saídas: sc1/pilot/outputs/records_<seed>.json (um registro por episódio e braço)
"""
from __future__ import annotations

import json
import sys
import time
from collections import deque
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "sc1" / "sim"), str(ROOT / "artifact")]
import sc1  # noqa: E402
from edge_runtime import MHEGScheduler, EAML  # noqa: E402
from edge_runtime.mheg import MHEGDecision  # noqa: E402
from edge_runtime.ossl import OSSLayer, OSSummary, ZState  # noqa: E402
from edge_runtime.event_guard import EventAwareGovernance  # noqa: E402
from experiments.e10_eaml import arms  # noqa: E402
from experiments.e10_eaml.arms import (_LEVELS, CONFIDENCE, SAR_WINDOW, UNIT_FRAMES,  # noqa: E402
                                       _mheg_policy, _respond, build_a2_policy, h_bin)
from experiments.e11_camera_ready.egs_audit import TickingGuard  # noqa: E402

SPEC = json.loads((ROOT / "artifact/experiments/e10_eaml/outputs/spec_e10.json").read_text(encoding="utf-8"))
A1C, A2C, MH = SPEC["a1_candidate"], SPEC["a2_config"], SPEC["mheg_config"]
T = sc1.S.WINDOW_T
OUT = ROOT / "sc1" / "pilot" / "outputs"
ARMS = ("REF", "A1", "A2", "A2-all", "A2T", "REF-G2", "A1-G2", "A2T-G1")
G1 = dict(theta_on=A1C["theta_on"], theta_off=A1C["theta_off"], gap=A1C["min_realert_gap"],
          amax=A1C["max_alerts_per_trip"], esc=A1C["escalation_delta"], endp=A1C["end_persistence"])
_g = A2C["guard"]
G2 = dict(theta_on=_g["theta_on"], theta_off=_g["theta_off"], gap=_g["min_realert_gap"],
          amax=_g["max_alerts_per_trip"], esc=_g["escalation_delta"], endp=_g["end_persistence"])


class CountingMHEG(MHEGScheduler):
    """MHEG congelado; registra se um cálculo forçado teria ocorrido de qualquer modo.
    forced_not_otherwise conta execuções forçadas em quadros nos quais o MHEG não teria
    computado. NÃO é o acréscimo líquido total de execuções: a execução forçada zera o
    contador de supressão e altera as decisões seguintes do MHEG; esse efeito indireto
    não é medido aqui."""

    def __init__(self, policy):
        super().__init__(policy)
        self.forced = 0; self.forced_not_otherwise = 0

    def decide(self, delta_x, entropy_prev):
        if self._force_requested:
            pol = self.policy
            would = (delta_x >= pol.tau_delta or entropy_prev >= pol.tau_h
                     or self._suppression_count >= pol.max_skip)
            self.forced += 1; self.forced_not_otherwise += int(not would)
        return super().decide(delta_x, entropy_prev)


class AlwaysCompute(CountingMHEG):
    def decide(self, delta_x, entropy_prev):
        self._force_requested = False
        return MHEGDecision(True, "all_frames", float(delta_x), float(entropy_prev), 0)


def _guard(cls, theta_off, gap, amax, esc, endp):
    return cls(theta_off=theta_off, min_realert_gap=gap, max_alerts_per_trip=amax,
               escalation_delta=esc, end_persistence=endp)


def _rec(ep, arm, alerts, ev_info, computed, forced, forced_not_otherwise):
    c = ep.comm
    return dict(arm=arm, persona=ep.persona, trip=ep.trip, slot=ep.slot, recipe=ep.recipe,
                cat=ep.sit.sc1_category, progressive=ep.progressive,
                requires=c.requires_alert, onset=c.onset, match_start=c.match_start,
                match_end=c.match_end, alerts=alerts, ev=ev_info, computed=computed,
                forced=forced, forced_not_otherwise=forced_not_otherwise)


# ------------------------------------------------------------------ REF e A1
def run_frame_guard(sd, all_frames, gp=None, name=None):
    gp = gp or G1
    pol = _mheg_policy(MH)
    out = []
    for persona, trip, episodes in sd.trips():
        g = _guard(EventAwareGovernance, gp["theta_off"], gp["gap"] * UNIT_FRAMES,
                   gp["amax"], gp["esc"], gp["endp"] * UNIT_FRAMES)
        ta = 0
        for ep in episodes:
            mheg = AlwaysCompute(pol) if all_frames else CountingMHEG(pol)
            p_last, h_last, t_last = 0.0, 1.0, -1
            win = deque(maxlen=SAR_WINDOW); alerts, info, comp = [], [], 0
            for t in range(T):
                d = mheg.decide(float(ep.dx[t]), h_last)
                if d.compute:
                    p_last = float(ep.p_obs[t]); h_last = h_bin(p_last); comp += 1; t_last = t
                win.append(0 if d.compute else 1)
                alert, red = g.step(p_last, gp["theta_on"], _LEVELS.level_of(p_last))
                if alert:
                    alerts.append(t)
                    # valor que disparou: p do último cálculo (idade = t − t_last)
                    info.append(dict(score=round(p_last, 4), red=int(red),
                                     dom_age=t - t_last, dom_reused=int(t_last != t),
                                     last_compute_age=t - t_last,
                                     sar12=round(sum(win) / len(win), 4)))
                    g.observe_response(int(_respond(ep, ta))); ta += 1
            out.append(_rec(ep, name or ("REF" if all_frames else "A1"), alerts, info, comp,
                            mheg.forced, mheg.forced_not_otherwise))
    return out


# ------------------------------------------------------------------ A2 e variantes
def run_a2_like(sd, arm):
    cfg = A2C
    if arm == "A2T-G1":
        cfg = dict(A2C, guard=dict(theta_on=G1["theta_on"], theta_off=G1["theta_off"],
                                   min_realert_gap=G1["gap"], max_alerts_per_trip=G1["amax"],
                                   escalation_delta=G1["esc"], end_persistence=G1["endp"]))
    pol = build_a2_policy(cfg, MH)
    out = []
    for persona, trip, episodes in sd.trips():
        g = _guard(TickingGuard if arm in ("A2T", "A2T-G1") else EventAwareGovernance, pol.theta_off,
                   pol.min_realert_gap, pol.max_alerts_per_trip, pol.escalation_delta,
                   pol.end_persistence)
        if arm in ("A2T", "A2T-G1"):
            g.C = __import__("collections").Counter()
        ta = 0
        for ep in episodes:
            mheg = AlwaysCompute(pol) if arm == "A2-all" else CountingMHEG(pol)
            ossl = OSSLayer(pol); eaml = EAML(pol, mheg=mheg); eaml.guard = g
            h_last = 1.0
            win = deque(maxlen=SAR_WINDOW); alerts, info, comp = [], [], 0
            for t in range(T):
                d = mheg.decide(float(ep.dx[t]), h_last)
                if d.compute:
                    p = float(ep.p_obs[t]); h_last = h_bin(p); comp += 1
                    ev = ossl.materialize(t, d, p_t=p, entropy_t=h_last, confidence_t=CONFIDENCE)
                else:
                    ev = ossl.materialize(t, d)
                win.append(0 if d.compute else 1)
                since_before = g._since_last
                dec = eaml.step(ev)
                if arm in ("A2T", "A2T-G1") and g._since_last == since_before:
                    g.tick(dec.episode_risk)                  # guarda não foi consultada
                if dec.action == "alert":
                    alerts.append(t)
                    items = eaml.buffer.items
                    dom = max(items, key=lambda e: e.p if isinstance(e, ZState) else e.carried_p)
                    src = dom.t if isinstance(dom, ZState) else dom.reused_from
                    info.append(dict(score=round(dec.episode_risk, 4), red=int(dec.redundant),
                                     dom_age=t - src, dom_reused=int(isinstance(dom, OSSummary)),
                                     last_compute_age=dec.last_compute_age,
                                     window_reused=round(dec.reused_ratio, 4),
                                     sar12=round(sum(win) / len(win), 4)))
                    eaml.observe_response(_respond(ep, ta)); ta += 1
            out.append(_rec(ep, arm, alerts, info, comp, mheg.forced, mheg.forced_not_otherwise))
    return out


def job(seed):
    t0 = time.time()
    sd = sc1.generate_seed_sc1(seed, keep=True)
    recs = run_frame_guard(sd, True) + run_frame_guard(sd, False)
    for arm in ("A2", "A2-all", "A2T", "A2T-G1"):
        recs += run_a2_like(sd, arm)
    recs += run_frame_guard(sd, True, G2, "REF-G2") + run_frame_guard(sd, False, G2, "A1-G2")
    # verificação: A1 e A2 aqui == executores congelados do artefato, alerta a alerta
    ref_a1 = arms.run_a1(sd, A1C, MH); ref_a2 = arms.run_a2(sd, A2C, MH)
    mine_a1 = [r["alerts"] for r in recs if r["arm"] == "A1"]
    mine_a2 = [r["alerts"] for r in recs if r["arm"] == "A2"]
    check = dict(a1_equal=mine_a1 == [r["alerts"] for r in ref_a1],
                 a2_equal=mine_a2 == [r["alerts"] for r in ref_a2],
                 a2_computed_equal=[r["computed"] for r in recs if r["arm"] == "A2"]
                 == [r["computed"] for r in ref_a2])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"records_{seed}.json").write_text(json.dumps(
        dict(seed=seed, guard_params=dict(G1=G1, G2=G2), n_trips=sd.n_trips, personas=sd.personas, exogenous_hash=sd.exogenous_hash,
             check=check, records=recs)), encoding="utf-8")
    return seed, check, round(time.time() - t0, 1)


if __name__ == "__main__":
    seeds = [int(s) for s in sys.argv[1].split(",")]
    for s in seeds:
        assert s not in sc1.RESERVED_SEEDS, s
    with Pool(min(len(seeds), 8)) as pool:
        for r in pool.imap_unordered(job, seeds):
            print(r, flush=True)
