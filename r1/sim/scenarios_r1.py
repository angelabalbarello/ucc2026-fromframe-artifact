"""R1 — ponte experimental do simulador revisado (não altera nenhum arquivo congelado).

Reproduz o laço de experiments/e10_eaml/scenarios.py::generate_seed com os MESMOS
quatro canais aleatórios independentes (receitas, gerador, observação, resposta) e
permite trocar, de forma explícita e isolada, a definição do risco latente que alimenta
a observação. Em ENV "E0" o resultado é bit a bit igual ao de generate_seed (testado).

Ambientes (ver r1/docs/R1_SPEC.md):
  E0  original      gerador v7,   latente = y_frame_clean                (E10)
  E1  A             gerador v7.1, latente = y_frame_clean                (pico de L02 segue o alvo)
  E2  A+C (R1)      gerador v7.1, latente = guarda_de_movimento(clip(y_frame_clean + ctx_sem_cinto))
  E3  A+Cfull       gerador v7.1, latente = y_frame_obs do gerador (contexto, cinto, eventos, guarda)
  E4  C             gerador v7,   latente = como E2 (atribui o efeito de C sem A)

ctx_sem_cinto = context_risk_boost do gerador sem o termo de cinto (+0.30), isto é, só
chuva (+0.10), noite (+0.07) e trânsito congestionado (+0.12). O termo de cinto é
excluído porque o próprio gerador o anota como gravidade de lesão, não probabilidade de
colisão (hipótese registrada em R1_SPEC.md, com E3 como sensibilidade).
"""
from __future__ import annotations

import hashlib
import importlib.util
import random as _random
import sys
from pathlib import Path
from typing import List

import numpy as np

ART = Path(__file__).resolve().parents[2] / "artifact"
if str(ART) not in sys.path:
    sys.path.insert(0, str(ART))

from experiments.e10_eaml import scenarios as S  # noqa: E402

_GEN = {}


def gen_module(version: str):
    """Carrega v7 (o mesmo módulo já usado por scenarios) ou v7_1 sem trocar o global."""
    if version == "v7":
        return S._gen
    if version not in _GEN:
        p = ART / "pipeline_completo" / "synthetic_driver_risk_v7_1.py"
        spec = importlib.util.spec_from_file_location("r1_sdr_v7_1", p)
        mod = importlib.util.module_from_spec(spec); sys.modules["r1_sdr_v7_1"] = mod
        spec.loader.exec_module(mod); _GEN[version] = mod
    return _GEN[version]


ENVS = {
    "E0": dict(gen="v7", latent="clean"),
    "E1": dict(gen="v7_1", latent="clean"),
    "E2": dict(gen="v7_1", latent="clean_ctx"),
    "E3": dict(gen="v7_1", latent="obs_full"),
    "E4": dict(gen="v7", latent="clean_ctx"),
}


def ctx_no_seatbelt(gen, X: np.ndarray, sensor_level: int) -> np.ndarray:
    """context_risk_boost do gerador menos o termo de cinto (mesmos limiares)."""
    out = np.empty(len(X))
    for t, v in enumerate(X):
        b = float(gen.context_risk_boost(v, sensor_level))
        speed = float(v[11] * 150.0)
        if sensor_level >= 2 and v[8] > 0.5 and speed > gen.SPEED_MOVE_THRESH:
            b -= 0.30
        out[t] = b
    return out


def latent(gen, env_latent: str, X, y_clean, y_obs, sensor_level):
    y_clean = np.asarray(y_clean, dtype=np.float64)
    if env_latent == "clean":
        return y_clean
    if env_latent == "obs_full":
        return np.asarray(y_obs, dtype=np.float64)
    if env_latent == "clean_ctx":
        y = np.clip(y_clean + ctx_no_seatbelt(gen, X, sensor_level), 0.0, 1.0)
        return np.array([gen.apply_motion_guard(float(y[t]), X[t], sensor_level)
                         for t in range(len(y))], dtype=np.float64)
    raise ValueError(env_latent)


def generate_seed_r1(seed: int, env: str = "E2", personas: List[str] = None,
                     n_trips: int = 20, noise_gain: float = None, keep_latent=False):
    """Igual a scenarios.generate_seed (osc_mix=False), com o latente do ambiente `env`."""
    cfg = ENVS[env]; gen = gen_module(cfg["gen"])
    recipes = {**gen.RECIPES_TRAIN, **gen.RECIPES_BORDERLINE}
    gain = S.OBS_NOISE_GAIN if noise_gain is None else noise_gain
    personas = personas or S.ALL_PERSONAS
    root = np.random.SeedSequence(seed)
    ss_recipe, ss_gen, ss_obs, ss_resp = root.spawn(4)
    rng_recipe = np.random.default_rng(ss_recipe)
    rng_obs = np.random.default_rng(ss_obs)
    rng_resp = np.random.default_rng(ss_resp)
    gen_seeds = np.random.default_rng(ss_gen).integers(0, 2**31 - 1, size=10_000_000)
    data = S.SeedData(seed=seed, personas=personas, n_trips=n_trips)
    digest = hashlib.sha256(); idx = 0
    for persona in personas:
        risk_mod = S._personas.PERSONAS[persona].risk_mod
        observability = S.PERSONA_PROFILES[persona][0]
        for trip in range(n_trips):
            order = list(S.TRIP_SLOTS); rng_recipe.shuffle(order)
            for slot, cat in enumerate(order):
                recipe = S.SLOT_POOLS[cat][int(rng_recipe.integers(0, len(S.SLOT_POOLS[cat])))]
                child = int(gen_seeds[idx]); idx += 1
                np.random.seed(child); _random.seed(child)
                X, _, y_clean, y_obs, meta = gen.generate_episode(
                    recipe, recipes, window=S.WINDOW_T, SENSOR_LEVEL=S.SENSOR_LEVEL)
                y = latent(gen, cfg["latent"], X, y_clean, y_obs, S.SENSOR_LEVEL)
                p_true = np.clip(y * risk_mod, 0, 1)
                eps = rng_obs.standard_normal(S.WINDOW_T)
                p_obs = np.clip(p_true + eps * gain * (1.2 - observability), 0, 1)
                ep = S.Episode(persona=persona, trip=trip, slot=slot, recipe=recipe,
                               categoria=meta["categoria"],
                               progressive=bool(recipes[recipe].get("progressive")),
                               onset=int(meta.get("event_start", -1)), p_obs=p_obs,
                               dx=S._dx_series(X), response_draw=float(rng_resp.uniform()))
                if keep_latent:
                    ep.latent = y; ep.p_true = p_true; ep.eps = eps; ep.X = X
                    ep.y_clean = np.asarray(y_clean, float); ep.meta = meta
                data.episodes.append(ep)
                digest.update(p_obs.tobytes()); digest.update(ep.dx.tobytes())
                digest.update(np.float64(ep.response_draw).tobytes())
    data.exogenous_hash = digest.hexdigest()
    return data
