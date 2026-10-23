"""EV1 — três famílias de decisão de alerta sobre o fluxo SC1, em condições compartilhadas.

Condições comuns a todas as famílias (EV1_PROTOCOL.md §3):
  - mesmo fluxo SC1 por semente (dx, p_sim, sorteio de resposta), mesma regra de resposta;
  - MHEG comum e congelado (τΔ, τH, max_skip do E10);
  - guarda de evento EventAwareGovernance por viagem, com RELÓGIO POR QUADRO: em todo
    quadro em que a guarda não é consultada, seus relógios avançam (tick), sem entrega;
  - θoff = θon − 0.03; escalonamento e persistência de fim pela configuração.

Famílias:
  S  salvaguarda simples      — escore = último p computado; guarda consultada todo quadro.
  F  salvaguarda com frescor  — S + regra de frescor (janela w_f=8 de proveniência): se o
                                 gatilho bruto dispara com fração reutilizada > ρmax, retém
                                 (tick) e, se a idade > age_max=4, pede recomputação.
  M  mediação (EAML)           — OSSL + EAML (janela W, R_E = 0.7·top-3 + 0.3·pico, gatilhos
                                 de RISCO, retenção por qualidade, recomputação forçada).
Opção all_frames=True: computa em todos os quadros (MHEG substituído); referência de custo.
"""
from __future__ import annotations

import pickle
import sys
from collections import deque
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "sc1" / "sim"), str(ROOT / "artifact")]
import sc1  # noqa: E402
from edge_runtime import MHEGScheduler, EAML  # noqa: E402
from edge_runtime.mheg import MHEGDecision  # noqa: E402
from edge_runtime.ossl import OSSLayer, OSSummary, ZState  # noqa: E402
from edge_runtime.event_guard import EventAwareGovernance  # noqa: E402
from experiments.e10_eaml.arms import (_LEVELS, CONFIDENCE, SAR_WINDOW, UNIT_FRAMES,  # noqa: E402
                                       _mheg_policy, _respond, build_a2_policy, h_bin)
import json  # noqa: E402

SPEC = json.loads((ROOT / "artifact/experiments/e10_eaml/outputs/spec_e10.json").read_text(encoding="utf-8"))
MH = SPEC["mheg_config"]                      # MHEG comum, congelado
T = sc1.S.WINDOW_T
CACHE = ROOT / "ev1" / "cache"
THETA_OFF_MARGIN = 0.03
W_F, AGE_MAX = 8, 4                           # família F (fixos)
THETA_EPISODE, M_PERSIST = 0.70, 3            # família M (fixos, valores do E10)


# ------------------------------------------------------------------ fluxo
def stream(seed: int, allow_reserved=False):
    """Fluxo SC1 mínimo da semente, em cache (só o que os braços e as métricas usam)."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"sc1_{seed}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    sd = sc1.generate_seed_sc1(seed, keep=True, allow_reserved=allow_reserved)
    trips = []
    for persona, trip, eps in sd.trips():
        lst = []
        for e in eps:
            c = e.comm
            lst.append(SimpleNamespace(
                persona=e.persona, trip=e.trip, slot=e.slot, recipe=e.recipe,
                cat=e.sit.sc1_category, progressive=bool(e.progressive),
                requires=bool(c.requires_alert), onset=int(c.onset),
                match_start=int(c.match_start), match_end=int(c.match_end),
                p_obs=e.p_obs.copy(), dx=e.dx.copy(), response_draw=float(e.response_draw)))
        trips.append((persona, trip, lst))
    out = dict(seed=seed, n_trips=sd.n_trips, personas=list(sd.personas),
               exogenous_hash=sd.exogenous_hash, trips=trips)
    f.write_bytes(pickle.dumps(out, protocol=4))
    return out


# ------------------------------------------------------------------ peças comuns
class CountingMHEG(MHEGScheduler):
    """MHEG congelado. forced_not_otherwise: execuções forçadas em quadros nos quais o
    MHEG não teria computado. Não é o acréscimo líquido total (a execução forçada zera o
    contador de supressão e altera decisões seguintes); o custo total é `computed`."""

    def __init__(self, policy):
        super().__init__(policy)
        self.forced = 0; self.forced_not_otherwise = 0

    def decide(self, delta_x, entropy_prev):
        if self._force_requested:
            p = self.policy
            would = (delta_x >= p.tau_delta or entropy_prev >= p.tau_h
                     or self._suppression_count >= p.max_skip)
            self.forced += 1; self.forced_not_otherwise += int(not would)
        return super().decide(delta_x, entropy_prev)


class AlwaysCompute(CountingMHEG):
    def decide(self, delta_x, entropy_prev):
        self._force_requested = False
        return MHEGDecision(True, "all_frames", float(delta_x), float(entropy_prev), 0)


def tick(g: EventAwareGovernance, score: float):
    """Relógio por quadro: avança como step() faria, sem abrir nem entregar
    (mesma lógica do TickingGuard do E11)."""
    g._since_last += 1
    if g._active:
        if score < g.theta_off:
            g._below_count += 1
            if g._below_count >= g.end_persistence:
                g._active = False; g._below_count = 0
        else:
            g._below_count = 0


def make_guard(cfg):
    return EventAwareGovernance(
        theta_off=cfg["theta_on"] - THETA_OFF_MARGIN,
        min_realert_gap=cfg["gap"] * UNIT_FRAMES, max_alerts_per_trip=cfg["amax"],
        escalation_delta=cfg["esc"], end_persistence=cfg["endp"] * UNIT_FRAMES)


def _rec(ep, alerts, info, computed, mheg):
    return dict(persona=ep.persona, trip=ep.trip, slot=ep.slot, recipe=ep.recipe, cat=ep.cat,
                progressive=ep.progressive, requires=ep.requires, onset=ep.onset,
                match_start=ep.match_start, match_end=ep.match_end, alerts=alerts, ev=info,
                computed=computed, forced=mheg.forced,
                forced_not_otherwise=mheg.forced_not_otherwise)


# ------------------------------------------------------------------ S e F
def run_sf(st, cfg, fresh: bool, all_frames=False):
    pol = _mheg_policy(MH)
    out = []
    for persona, trip, episodes in st["trips"]:
        g = make_guard(cfg); ta = 0
        for ep in episodes:
            mheg = AlwaysCompute(pol) if all_frames else CountingMHEG(pol)
            p_last, h_last, t_last, age = 0.0, 1.0, -1, 0
            win = deque(maxlen=SAR_WINDOW); wf = deque(maxlen=W_F)
            alerts, info, comp = [], [], 0
            for t in range(T):
                d = mheg.decide(float(ep.dx[t]), h_last)
                if d.compute:
                    p_last = float(ep.p_obs[t]); h_last = h_bin(p_last); comp += 1
                    t_last = t; age = 0
                else:
                    age += 1
                win.append(0 if d.compute else 1); wf.append(0 if d.compute else 1)
                if fresh and p_last >= cfg["theta_on"] and sum(wf) / len(wf) > cfg["rho_max"]:
                    if age > AGE_MAX:
                        mheg.request_force_compute()
                    tick(g, p_last)                       # retém: guarda não consultada
                    continue
                alert, red = g.step(p_last, cfg["theta_on"], _LEVELS.level_of(p_last))
                if alert:
                    alerts.append(t)
                    info.append((int(red), int(t_last != t), t - t_last,
                                 round(sum(win) / len(win), 4)))
                    g.observe_response(int(_respond(ep, ta))); ta += 1
            out.append(_rec(ep, alerts, info, comp, mheg))
    return out


# ------------------------------------------------------------------ M
def run_m(st, cfg, all_frames=False):
    pol = build_a2_policy(dict(window_w=cfg["W"], m_persistence=M_PERSIST,
                               theta_episode=THETA_EPISODE,
                               guard=dict(theta_on=cfg["theta_on"],
                                          theta_off=cfg["theta_on"] - THETA_OFF_MARGIN,
                                          min_realert_gap=cfg["gap"],
                                          max_alerts_per_trip=cfg["amax"],
                                          escalation_delta=cfg["esc"],
                                          end_persistence=cfg["endp"])), MH)
    out = []
    for persona, trip, episodes in st["trips"]:
        g = make_guard(cfg); ta = 0
        for ep in episodes:
            mheg = AlwaysCompute(pol) if all_frames else CountingMHEG(pol)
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
                before = g._since_last
                dec = eaml.step(ev)
                if g._since_last == before:
                    tick(g, dec.episode_risk)              # relógio por quadro
                if dec.action == "alert":
                    alerts.append(t)
                    dom = max(eaml.buffer.items, key=lambda e: e.p if isinstance(e, ZState) else e.carried_p)
                    src = dom.t if isinstance(dom, ZState) else dom.reused_from
                    info.append((int(dec.redundant), int(isinstance(dom, OSSummary)), t - src,
                                 round(sum(win) / len(win), 4)))
                    eaml.observe_response(_respond(ep, ta)); ta += 1
            out.append(_rec(ep, alerts, info, comp, mheg))
    return out


def run(st, family, cfg, all_frames=False):
    if family == "S":
        return run_sf(st, cfg, False, all_frames)
    if family == "F":
        return run_sf(st, cfg, True, all_frames)
    if family == "M":
        return run_m(st, cfg, all_frames)
    raise ValueError(family)
