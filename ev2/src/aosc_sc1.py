"""EV2 — A-OSC-SC1 stress generator (decision P1, 14/12/2026; spec: docs/AOSC_SC1_SPEC.md).

Oscillating-exposure stress built ON TOP of SC1, without editing sc1/sim/sc1.py:

  reference_osc[t] = clip(reference[t] * (1 + A*sin(2*pi*t/P + phi)), 0, 1)

applied for t >= onset in episodes that require an alert, and over the whole episode in
the others. Everything else is SC1 unchanged and drawn in the same order: recipes, the
situation (states, context, X), the communication reference (requires/onset/interval),
dx (computed from X, so the oscillation never enters the gate), the persona exposure,
the observation noise (same gain, same draws) and the response draw. The phase phi is
drawn once per episode, in loop order, from a FIFTH RNG channel
SeedSequence(seed).spawn(5)[4]; the four SC1 channels are spawn(5)[0..3], which are the
same streams as SC1's spawn(4). With A = 0 the output is bit-identical to SC1 (tested).

No seed check happens here: callers go through stream.stream(), which runs seeds.check()
before any cache lookup or call to this module.
"""
from __future__ import annotations

import hashlib
import random as _random
import sys
from pathlib import Path

import numpy as np

EV2 = Path(__file__).resolve().parents[1]
ROOT = EV2.parent

DEFAULT_AMP = 0.30
DEFAULT_PERIOD = 24          # frames (= 2.5 s at 96 frames / 10 s)


def _sc1():
    for p in (str(ROOT / "artifact"), str(ROOT / "sc1" / "sim")):
        if p not in sys.path:
            sys.path.insert(0, p)
    import sc1  # noqa: E402
    return sc1


def oscillation_factor(T: int, amp: float, period: int, phi: float) -> np.ndarray:
    t = np.arange(T, dtype=np.float64)
    return 1.0 + amp * np.sin(2.0 * np.pi * t / period + phi)


def apply_oscillation(reference: np.ndarray, requires: bool, onset: int,
                      amp: float, period: int, phi: float) -> np.ndarray:
    ref = np.asarray(reference, dtype=np.float64)
    if amp == 0.0:
        return ref.copy()
    T = len(ref)
    mask = np.arange(T) >= onset if requires else np.ones(T, dtype=bool)
    out = ref.copy()
    out[mask] = np.clip(ref[mask] * oscillation_factor(T, amp, period, phi)[mask], 0.0, 1.0)
    return out


def generate_seed_aosc(seed: int, amp: float = DEFAULT_AMP, period: int = DEFAULT_PERIOD,
                       personas=None, n_trips: int = 20, noise_gain=None, keep: bool = True):
    """Mirror of sc1.generate_seed_sc1 (same loop, same four channels) + phase channel."""
    sc1 = _sc1()
    S = sc1.S
    noise_gain = sc1.OBS_NOISE_GAIN if noise_gain is None else noise_gain
    personas = personas or S.ALL_PERSONAS
    root = np.random.SeedSequence(seed)
    ss_recipe, ss_gen, ss_obs, ss_resp, ss_osc = root.spawn(5)
    rng_recipe = np.random.default_rng(ss_recipe)
    rng_obs = np.random.default_rng(ss_obs)
    rng_resp = np.random.default_rng(ss_resp)
    rng_osc = np.random.default_rng(ss_osc)
    gen_seeds = np.random.default_rng(ss_gen).integers(0, 2**31 - 1, size=10_000_000)
    data = S.SeedData(seed=seed, personas=personas, n_trips=n_trips)
    digest = hashlib.sha256(); idx = 0
    for persona in personas:
        risk_mod = S._personas.PERSONAS[persona].risk_mod
        omega = S.PERSONA_PROFILES[persona][0]
        for trip in range(n_trips):
            order = list(S.TRIP_SLOTS); rng_recipe.shuffle(order)
            for slot, cat in enumerate(order):
                recipe = S.SLOT_POOLS[cat][int(rng_recipe.integers(0, len(S.SLOT_POOLS[cat])))]
                child = int(gen_seeds[idx]); idx += 1
                np.random.seed(child); _random.seed(child)
                sit = sc1.build_situation(recipe, sc1.PERSISTENT_CONTEXT)
                cr = sc1.communication_reference(sit)
                phi = float(rng_osc.uniform(0.0, 2.0 * np.pi))
                ref_osc = apply_oscillation(sit.reference, cr.requires_alert, cr.onset, amp, period, phi)
                ref_p = np.clip(ref_osc * risk_mod, 0, 1)
                eps = rng_obs.standard_normal(S.WINDOW_T)
                p_sim = np.clip(ref_p + eps * noise_gain * (1.2 - omega), 0, 1)
                ep = S.Episode(persona=persona, trip=trip, slot=slot, recipe=recipe,
                               categoria=sit.hist_category, progressive=sit.progressive,
                               onset=cr.onset if cr.requires_alert else sit.meta.get("event_start", -1),
                               p_obs=p_sim, dx=S._dx_series(sit.X),
                               response_draw=float(rng_resp.uniform()))
                if keep:
                    ep.sit = sit; ep.ref_persona = ref_p; ep.eps = eps; ep.comm = cr
                    ep.osc = dict(amp=amp, period=period, phi=phi)
                data.episodes.append(ep)
                digest.update(p_sim.tobytes()); digest.update(ep.dx.tobytes())
                digest.update(np.float64(ep.response_draw).tobytes())
    data.exogenous_hash = digest.hexdigest()
    return data
