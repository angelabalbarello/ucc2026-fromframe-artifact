"""EV2 — arms: B0 (historical M108, instrumented), C_age, I1-I5, combination and controls.

B0 runs the HISTORICAL components unchanged: artifact/edge_runtime (EAML, OSSL, MHEG,
event guard) and ev1/src/families.py (guard construction, per-frame clock `tick`, response
rule). Instrumentation only READS the EAML buffer after each decision; it never changes a
decision (tests compare B0 with families.run_m alert by alert).

All other M arms use EAMLx, a subclass of the historical EAML whose `step` reproduces the
historical decision order exactly when every hook is off (tested), plus explicit hooks:

  refresh_age  "window_truncated" (historical) | "since_last_compute" (C_age; port of
               the candidate correction codex/artifact-corrections 8a5172a)
  fresh_w      I1: reuse share for quality/refresh measured on a separate buffer of the
               last fresh_w frames (risk window W unchanged)
  alpha        I2: reuse index mean(reuse_i * (1 + alpha*min(age_src_i, 8)/8)) over W
               (combined with I1: the same index over the I1 freshness buffer)
  lam          I3: effective p = lam*p for copies in peak, top-k, persistence, slope, class, R_E
  i4_age       I4: hold while a top-3 RAW item is a copy whose source age > i4_age; request
               one computation at t+1 per new offending source set

Decision order inside EAMLx.step (each frame):
  1 push evidence; served-request bookkeeping (I4)
  2 statistics on the (effective) window; reuse index rho (W | I1 | I2)
  3 RISK triggers (historical, on effective values)       -> none: action "none"
  4 historical forced refresh: rho > rho_max and age_refresh > max_skip_safe
  5 I4 copy-dominance hold (+ request)                    -> action "hold"
  6 quality/confidence/noise holds (historical)
  7 event guard (historical); the runner ticks the guard once if it was not consulted
MHEG variants act before the EAML: I5 (risk-dependent max_skip from the last COMPUTED p),
uniform max_skip=2 control, random causal forced computations (separate RNG).
"""
from __future__ import annotations

import dataclasses
import sys
from collections import deque
from pathlib import Path

import numpy as np

EV2 = Path(__file__).resolve().parents[1]
ROOT = EV2.parent
sys.path.insert(0, str(ROOT / "ev1" / "src"))
import families as FAM  # noqa: E402  (historical; puts sc1/sim and artifact on sys.path)
from edge_runtime.eaml import EAML, AlertDecision, _p_of  # noqa: E402
from edge_runtime.ossl import OSSLayer, OSSummary, ZState  # noqa: E402
from experiments.e10_eaml.arms import (_LEVELS, CONFIDENCE, SAR_WINDOW, _respond,  # noqa: E402
                                       build_a2_policy, h_bin)

T = FAM.T
AGE_CAP_I2 = 8
STALE = 0.60


# ----------------------------------------------------------------- evidence helpers
def src_t(e) -> int:
    return e.t if isinstance(e, ZState) else int(e.reused_from)


def is_copy(e) -> bool:
    return isinstance(e, OSSummary)


def ranked(items, values):
    """Fixed ranking: value descending, then item instant ascending (older first)."""
    return [it for _, _, it in sorted(((-v, it.t, it) for v, it in zip(values, items)),
                                      key=lambda x: (x[0], x[1]))]


def ranked_newest_first(items, values):
    return [it for _, _, it in sorted(((-v, -it.t, it) for v, it in zip(values, items)),
                                      key=lambda x: (x[0], x[1]))]


def audit_alert(t, items, eff_values, rho12, rho_w, lam=None):
    """Per-alert provenance record (LOG_SCHEMA.md). Raw and effective rankings separately."""
    raw = [_p_of(e) for e in items]
    n = len(items); k = min(3, n)
    top_raw = ranked(items, raw)[:k]
    top_eff = ranked(items, eff_values)[:k]
    top_raw_new = ranked_newest_first(items, raw)[:k]
    cr = sum(is_copy(e) for e in top_raw); ce = sum(is_copy(e) for e in top_eff)
    cn = sum(is_copy(e) for e in top_raw_new)
    # tie at the top-3 boundary: the k-th and (k+1)-th raw values are equal
    srt = sorted(raw, reverse=True)
    tie = n > k and abs(srt[k - 1] - srt[k]) < 1e-15
    dom = top_raw[0] if top_raw else None
    return dict(
        t=t, n_win=n, short_window=n < 3, rho12=round(rho12, 6), rhoW=round(rho_w, 6),
        top3_raw=[(it.t, src_t(it), int(is_copy(it)), round(_p_of(it), 6)) for it in top_raw],
        top3_eff=[(it.t, src_t(it), int(is_copy(it))) for it in top_eff],
        dsr2_raw=int(cr >= 2), dsr1_raw=int(cr >= 1), dsr2_eff=int(ce >= 2), dsr1_eff=int(ce >= 1),
        dsr2_raw_newest=int(cn >= 2), tie_top3=int(tie),
        n_sources_top3=len({src_t(it) for it in top_raw}),
        dom_copy=int(is_copy(dom)) if dom else 0, dom_src_age=(t - src_t(dom)) if dom else None,
        ages_src_top3=[t - src_t(it) for it in top_raw], ages_item_top3=[t - it.t for it in top_raw])


# ----------------------------------------------------------------- EAMLx
class EAMLx(EAML):
    def __init__(self, policy, mheg=None, *, refresh_age="window_truncated", fresh_w=None,
                 alpha=None, lam=None, i4_age=None):
        super().__init__(policy, mheg=mheg)
        assert refresh_age in ("window_truncated", "since_last_compute")
        self.refresh_age = refresh_age
        self.fresh = deque(maxlen=fresh_w) if fresh_w else None
        self.alpha, self.lam, self.i4_age = alpha, lam, i4_age
        self.i4_pending = None; self.i4_served = set()
        self.c = dict(i4_holds=0, i4_requests=0, i4_served=0, i4_renew_skipped=0)
        self.last_eff = None

    def _eff(self, items):
        raw = [_p_of(e) for e in items]
        if self.lam is None:
            return raw
        return [p * self.lam if is_copy(e) else p for p, e in zip(raw, items)]

    def step(self, ev):
        pol = self.policy
        self.buffer.push(ev)
        if self.fresh is not None:
            self.fresh.append((1 if is_copy(ev) else 0, src_t(ev)))
        if self.i4_pending is not None:                  # a request is always served at t+1
            self.i4_served.add(self.i4_pending); self.i4_pending = None; self.c["i4_served"] += 1
        items = self.buffer.items
        ps = self._eff(items); self.last_eff = ps
        # --- statistics (same expressions as EpisodicBuffer when lam is None)
        peak = max(ps, default=0.0)
        tk = sorted(ps, reverse=True)[:pol.top_k]
        top_k = sum(tk) / len(tk) if tk else 0.0
        persistence = 0
        for p in reversed(ps):
            if pol.level_of(p) in ("Alert", "Critical"):
                persistence += 1
            else:
                break
        n = len(ps)
        if n < 2:
            slope = 0.0
        else:
            xm = (n - 1) / 2.0; ym = sum(ps) / n
            num = sum((i - xm) * (p - ym) for i, p in enumerate(ps))
            den = sum((i - xm) ** 2 for i in range(n))
            slope = num / den if den else 0.0
        if self.fresh is not None and self.alpha is not None:      # C: I2 weights the I1 buffer
            reused = sum((1 + self.alpha * min(ev.t - s_, AGE_CAP_I2) / AGE_CAP_I2)
                         for f_, s_ in self.fresh if f_) / len(self.fresh)
        elif self.fresh is not None:
            reused = sum(f_ for f_, _ in self.fresh) / len(self.fresh)
        elif self.alpha is not None:
            reused = sum((1 + self.alpha * min(ev.t - src_t(e), AGE_CAP_I2) / AGE_CAP_I2)
                         for e in items if is_copy(e)) / len(items)
        else:
            reused = self.buffer.reused_ratio()
        age = self.buffer.last_compute_age()
        age_refresh = age if self.refresh_age == "window_truncated" else (
            0 if isinstance(ev, ZState) else int(ev.elapsed_since_compute))
        confidence = self.buffer.mean_confidence()
        episode_risk = 0.7 * top_k + 0.3 * peak
        quality = "sufficient"
        if self.buffer.has_unsafe_suppression() or reused > pol.reused_ratio_max:
            quality = "insufficient"
        risk_reasons = []
        if peak >= pol.theta_peak:
            risk_reasons.append("peak")
        if top_k >= pol.theta_episode:
            risk_reasons.append("top_k")
        if persistence >= pol.m_persistence:
            risk_reasons.append("persistence")
        if len(self.buffer) >= 3 and slope >= pol.theta_slope:
            risk_reasons.append("escalation")
        base = dict(t=ev.t, episode_risk=episode_risk, peak=peak, mean_top_k=top_k,
                    persistence=persistence, escalation_slope=slope, reused_ratio=reused,
                    last_compute_age=age, confidence=confidence, evidence_quality=quality,
                    risk_reasons=tuple(risk_reasons), episode_id=self._episode_id)
        if not risk_reasons:
            return AlertDecision(action="none", **base)
        if reused > pol.reused_ratio_max and age_refresh > pol.max_skip_safe:
            if self.mheg is not None:
                self.mheg.request_force_compute()
            return AlertDecision(action="force_compute_before_alert", guard_blocks=("stale_evidence",), **base)
        if self.i4_age is not None:
            raw = [_p_of(e) for e in items]
            top = ranked(items, raw)[:3]
            off = frozenset(src_t(e) for e in top if is_copy(e) and ev.t - src_t(e) > self.i4_age)
            if off:
                self.c["i4_holds"] += 1
                if self.i4_pending is None and off not in self.i4_served and self.mheg is not None:
                    self.mheg.request_force_compute(); self.i4_pending = off; self.c["i4_requests"] += 1
                elif off in self.i4_served:
                    self.c["i4_renew_skipped"] += 1
                return AlertDecision(action="hold", guard_blocks=("i4_copy_dominance",), **base)
        blocks = []
        if confidence < pol.theta_conf:
            blocks.append("low_confidence")
        if self.suppress_alert_noise:
            blocks.append("alert_noise")
        if quality != "sufficient":
            blocks.append("evidence_quality")
        if blocks:
            return AlertDecision(action="hold", guard_blocks=tuple(blocks), **base)
        dominant = pol.level_of(peak)
        delivered, redundant = self.guard.step(score=episode_risk, theta=pol.theta_on, rclass=dominant)
        if self.guard._active and not self._guard_was_active:
            self._episode_id += 1
            base["episode_id"] = self._episode_id
        self._guard_was_active = self.guard._active
        if delivered:
            return AlertDecision(action="alert", redundant=bool(redundant), **base)
        return AlertDecision(action="hold", guard_blocks=("event_guard",), **base)


# ----------------------------------------------------------------- MHEG variants
class RiskSkipMHEG(FAM.CountingMHEG):
    """I5: max_skip_risk while the last COMPUTED p >= q (never the current, uncomputed p)."""
    def __init__(self, policy, max_skip_risk, q):
        super().__init__(policy)
        self._p_default = policy
        self._p_risk = dataclasses.replace(policy, max_skip=max_skip_risk)
        self.q = q; self.last_computed_p = None; self.risk_frames = 0

    def note_compute(self, p):
        self.last_computed_p = p

    def decide(self, delta_x, entropy_prev):
        risky = self.last_computed_p is not None and self.last_computed_p >= self.q
        self.policy = self._p_risk if risky else self._p_default
        self.risk_frames += int(risky)
        return super().decide(delta_x, entropy_prev)


class RandomForceMHEG(FAM.CountingMHEG):
    """Causal random forced computations, independent of risk; one draw per frame from an
    RNG separate from the environment (draws do not depend on decisions)."""
    def __init__(self, policy, prob, rng):
        super().__init__(policy)
        self.prob, self.rng = prob, rng; self.random_requests = 0

    def decide(self, delta_x, entropy_prev):
        if self.rng.random() < self.prob:
            self._force_requested = True; self.random_requests += 1
        return super().decide(delta_x, entropy_prev)


def control_rng(seed, persona, trip, slot):
    pid = int(str(persona).lstrip("P"))
    return np.random.default_rng(np.random.SeedSequence([int(seed), pid, int(trip), int(slot), 0xF0CE]))


# ----------------------------------------------------------------- policy
def m_policy(cfg):
    return build_a2_policy(dict(window_w=cfg["W"], m_persistence=FAM.M_PERSIST,
                                theta_episode=FAM.THETA_EPISODE,
                                guard=dict(theta_on=cfg["theta_on"],
                                           theta_off=cfg["theta_on"] - FAM.THETA_OFF_MARGIN,
                                           min_realert_gap=cfg["gap"], max_alerts_per_trip=cfg["amax"],
                                           escalation_delta=cfg["esc"], end_persistence=cfg["endp"])), FAM.MH)


# ----------------------------------------------------------------- runner
def run_m(st, arm):
    """arm = dict(cfg=..., eaml=None|{hooks}, mheg={"kind": counting|risk_skip|uniform|random, ...}).
    eaml=None -> historical EAML class (B0). Returns EV1-compatible episode records + 'ev2'."""
    cfg = arm["cfg"]; pol = m_policy(cfg)
    mk = arm.get("mheg", {"kind": "counting"}); hooks = arm.get("eaml")
    out = []
    for persona, trip, episodes in st["trips"]:
        g = FAM.make_guard(cfg); ta = 0
        for ep in episodes:
            if mk["kind"] == "counting":
                mheg = FAM.CountingMHEG(pol)
            elif mk["kind"] == "uniform":
                mheg = FAM.CountingMHEG(dataclasses.replace(pol, max_skip=mk["max_skip"]))
            elif mk["kind"] == "risk_skip":
                mheg = RiskSkipMHEG(pol, mk["max_skip_risk"], mk["q"])
            elif mk["kind"] == "random":
                mheg = RandomForceMHEG(pol, mk["prob"], control_rng(st["seed"], persona, trip, ep.slot))
            else:
                raise ValueError(mk)
            ossl = OSSLayer(pol)
            eaml = EAML(pol, mheg=mheg) if hooks is None else EAMLx(pol, mheg=mheg, **hooks)
            eaml.guard = g
            h_last = 1.0
            win = deque(maxlen=SAR_WINDOW); alerts, info, comp = [], [], 0
            audit, holds, first = [], {}, True
            for t in range(T):
                d = mheg.decide(float(ep.dx[t]), h_last)
                if d.compute:
                    p = float(ep.p_obs[t]); h_last = h_bin(p); comp += 1
                    ev = ossl.materialize(t, d, p_t=p, entropy_t=h_last, confidence_t=CONFIDENCE)
                    if isinstance(mheg, RiskSkipMHEG):
                        mheg.note_compute(p)
                else:
                    ev = ossl.materialize(t, d)
                win.append(0 if d.compute else 1)
                before = g._since_last
                dec = eaml.step(ev)
                if g._since_last == before:
                    FAM.tick(g, dec.episode_risk)
                if dec.action in ("hold", "force_compute_before_alert"):
                    for b in dec.guard_blocks:
                        holds[b] = holds.get(b, 0) + 1
                if dec.action == "alert":
                    alerts.append(t)
                    items = eaml.buffer.items
                    dom = max(items, key=lambda e: e.p if isinstance(e, ZState) else e.carried_p)
                    src = dom.t if isinstance(dom, ZState) else dom.reused_from
                    s12 = sum(win) / len(win)
                    info.append((int(dec.redundant), int(isinstance(dom, OSSummary)), t - src, round(s12, 4)))
                    eff = eaml.last_eff if hooks is not None else [_p_of(e) for e in items]
                    a = audit_alert(t, items, eff, s12, eaml.buffer.reused_ratio())
                    a["first_in_episode"] = int(first); first = False
                    a["redundant"] = int(dec.redundant)
                    audit.append(a)
                    eaml.observe_response(_respond(ep, ta)); ta += 1
            rec = FAM._rec(ep, alerts, info, comp, mheg)
            c = getattr(eaml, "c", {})
            rec["ev2"] = dict(audit=audit, holds=holds,
                              i4_requests=c.get("i4_requests", 0), i4_served=c.get("i4_served", 0),
                              i4_unserved_boundary=int(getattr(eaml, "i4_pending", None) is not None),
                              i4_holds=c.get("i4_holds", 0), i4_renew_skipped=c.get("i4_renew_skipped", 0),
                              random_requests=getattr(mheg, "random_requests", 0),
                              risk_skip_frames=getattr(mheg, "risk_frames", 0),
                              hist_force_requests=holds.get("stale_evidence", 0),
                              guard_alerts_trip=g._alerts)
            out.append(rec)
    return out


def run_sf(st, family, cfg):
    """Historical S/F families (EV1), unchanged; native metrics only (no top-3 audit)."""
    return FAM.run_sf(st, cfg, family == "F")
