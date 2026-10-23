"""SC1 — simulador de comunicação de eventos sintéticos, versão 1 (experimental).

Separa quatro elementos (sc1/docs/SC1_SPEC.md):
  A. situação gerada   — estados comportamentais, contexto, duração e transições
                         (funções de estado e sorteios do gerador histórico v7);
  B. escore de referência — intensidade operacional sintética do risco, em [0, 1];
                         não é probabilidade calibrada de colisão;
  C. previsão simulada  — observação imperfeita disponível quando o método executa
                         (não há detector treinado);
  D. referência de comunicação — evento que exige aviso, intervalo de correspondência,
                         regra de perda e de repetição, definidos só pela situação.

Implementação mínima: carrega uma INSTÂNCIA ISOLADA do gerador v7 (o arquivo congelado
não é alterado) e substitui apenas `curve_for_name` dessa instância por uma função que
lê parâmetros explícitos por receita (SC1_RECIPES). A ordem dos sorteios é a do
gerador histórico; para toda receita cujo componente comportamental é igual ao
histórico, a situação e os atributos X são bit a bit idênticos (testado).
"""
from __future__ import annotations

import hashlib
import importlib.util
import random as _random
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "artifact"
if str(ART) not in sys.path:
    sys.path.insert(0, str(ART))
from experiments.e10_eaml import scenarios as S  # noqa: E402  (personas, mix, Episode, SeedData)

# --------------------------------------------------------------- gerador isolado
_spec = importlib.util.spec_from_file_location(
    "sc1_gen_v7", ART / "pipeline_completo" / "synthetic_driver_risk_v7.py")
G = importlib.util.module_from_spec(_spec); sys.modules["sc1_gen_v7"] = G
_spec.loader.exec_module(G)
_HIST_CURVE = G.curve_for_name            # função histórica (para referência e testes)
HIST_RECIPES = {**G.RECIPES_TRAIN, **G.RECIPES_BORDERLINE}

# --------------------------------------------------------------- parâmetros SC1
BASE_LEVEL = 0.05                         # nível de base (= LOW_RISK_BASE histórico)
# contexto: termos aditivos, aplicados por quadro a partir da situação (X), uma vez só
CONTEXT_TERMS = {"rain": (19, 0.10), "night": (20, 0.07), "congested": (23, 0.12)}
SMOOTHING_FRAMES = 3                      # suavização CAUSAL (média dos 3 últimos quadros)
# Cauda persistente dos críticos — parâmetros explícitos (valores numéricos do v7, que os
# lia de constantes globais e de risk_target). Mesma ordem de sorteios do histórico:
# (1) rand() < p; (2) piso da cauda ~ U(floor); (3) piso da zona final ~ U(final_floor).
# start = max(último valor do segmento, piso da cauda, start_level); decaimento linear
# até o piso; zona final = últimos final_zone quadros com piso U(final_floor).
TAIL_COMMON = dict(p=0.30, floor=(0.12, 0.24), final_zone=6, final_floor=(0.16, 0.28))

# Categorias SC1 (nomes novos) e correspondência com os rótulos históricos
SC1_CATEGORY = {"Normal": "Normal", "Atencao": "Atenção", "Alerta": "Limítrofe",
                "Critico": "Crítico"}

# event = None: sem evento comportamental (a situação só tem ESTADO_NORMAL).
# shape: "bump" (seno), "pulse" (subida em L/4 e queda até 0.2), "sine_spike"
#        (seno + degrau final de +0.15), "progressive" (latente→transição→pico sorteado).
# peak: pico do componente comportamental (antes do contexto e da suavização).
SC1_RECIPES: Dict[str, dict] = {
    "N01": dict(event=None), "N02": dict(event=None), "N03": dict(event=None),
    "A01": dict(event=None), "A02": dict(event=None), "A03": dict(event=None),
    "L01": dict(event=dict(shape="bump", peak=0.43)),
    "L02": dict(event=dict(shape="pulse", peak=0.40)),
    "L03": dict(event=dict(shape="bump", peak=0.45)),
    "C01": dict(event=dict(shape="pulse", peak=1.00)),
    "C02": dict(event=dict(shape="sine_spike", peak=0.92, spike=0.15)),
    "C03": dict(event=dict(shape="sine_spike", peak=0.97, spike=0.15)),
    "C04": dict(event=dict(shape="pulse", peak=0.98)),
    **{rid: dict(event=dict(shape="progressive",
                            peak_lo=round(max(0.78, HIST_RECIPES[rid]["risk_target"] - 0.08), 2),
                            peak_hi=round(min(1.0, max(0.95, HIST_RECIPES[rid]["risk_target"])), 2)))
       for rid in ("C05", "C06", "C07", "C08", "C09", "C10")},
}
for _rid, _spec in SC1_RECIPES.items():
    if HIST_RECIPES[_rid]["categoria"] == "Critico":
        # start_level = min(0.90, risk_target histórico), agora declarado por receita
        _spec["tail"] = dict(TAIL_COMMON, start_level=round(min(0.90, HIST_RECIPES[_rid]["risk_target"]), 2))
ALLOWED_TAIL_KEYS = {"p", "floor", "final_zone", "final_floor", "start_level"}
ALLOWED_EVENT_KEYS = {"bump": {"shape", "peak"}, "pulse": {"shape", "peak"},
                      "sine_spike": {"shape", "peak", "spike"},
                      "progressive": {"shape", "peak_lo", "peak_hi"}}


def validate_recipes(recipes=SC1_RECIPES):
    """Nenhum parâmetro silenciosamente ignorado: chaves exatas por formato; receitas
    sem segmento comportamental não podem declarar evento, e vice-versa."""
    for rid, p in recipes.items():
        crit = HIST_RECIPES[rid]["categoria"] == "Critico"
        assert set(p) == ({"event", "tail"} if crit else {"event"}), (rid, p)
        if crit:
            assert set(p["tail"]) == ALLOWED_TAIL_KEYS, (rid, p["tail"])
        seq = HIST_RECIPES[rid]["sequence"]
        has_seg = any(name != "ESTADO_NORMAL" for name, _, _ in seq)
        ev = p["event"]
        assert (ev is not None) == has_seg, (rid, "evento declarado sem segmento ou vice-versa")
        if ev is not None:
            assert set(ev) == ALLOWED_EVENT_KEYS[ev["shape"]], (rid, ev)
            if ev["shape"] == "progressive":
                assert HIST_RECIPES[rid].get("progressive"), rid
    return True


validate_recipes()

# Condições ambientais persistentes no episódio (10 s): chuva e noite declaradas em
# qualquer bloco da receita valem para todos os blocos. O trânsito pode mudar por bloco
# (C04, C08). Alternativa registrada para sensibilidade: PERSISTENT_CONTEXT = ().
PERSISTENT_CONTEXT = ("is_raining", "is_night")


def sc1_sequence(rid, persistent=PERSISTENT_CONTEXT):
    seq = HIST_RECIPES[rid]["sequence"]
    flags = {k: True for k in persistent if any(kw.get(k) for _, _, kw in seq)}
    return [(name, dur, {**kw, **flags}) for name, dur, kw in seq]


def sc1_recipes(persistent=PERSISTENT_CONTEXT):
    return {rid: {**spec, "sequence": sc1_sequence(rid, persistent)}
            for rid, spec in HIST_RECIPES.items()}


_RECIPES_RUN = {"default": sc1_recipes()}
_CURRENT = {"rid": None}


def _sc1_curve(cname: str, L: int, risk_target: float) -> np.ndarray:
    """Substitui curve_for_name na instância isolada: usa só os parâmetros SC1 da receita
    corrente. Consome os mesmos sorteios que a família histórica correspondente."""
    ev = SC1_RECIPES[_CURRENT["rid"]]["event"]
    shape = ev["shape"]
    if shape == "bump":
        return np.clip(G.curve_sine_bump(L, peak=ev["peak"]), 0, 1)
    if shape == "pulse":
        step = max(5, L // 4)
        return np.clip(np.concatenate([
            np.linspace(0.1, ev["peak"], step, dtype=np.float32),
            np.linspace(ev["peak"], 0.2, L - step, dtype=np.float32)]), 0, 1)
    if shape == "sine_spike":
        base = G.curve_sine_bump(L, peak=ev["peak"])
        base[L - max(3, L // 15):] = np.clip(ev["peak"] + ev["spike"], 0, 1)
        return np.clip(base, 0, 1)
    if shape == "progressive":
        return G.curve_progressive_critical(
            T=L,
            onset_gap=np.random.randint(G.PROG_ONSET_GAP_MIN, G.PROG_ONSET_GAP_MAX + 1),
            latent_level=np.random.uniform(G.PROG_LATENT_LOW_MIN, G.PROG_LATENT_LOW_MAX),
            transition_target=np.random.uniform(G.PROG_TRANSITION_TARGET_MIN,
                                                G.PROG_TRANSITION_TARGET_MAX),
            peak=np.random.uniform(ev["peak_lo"], ev["peak_hi"]))
    raise ValueError(shape)


G.curve_for_name = _sc1_curve
_HIST_TAIL = G.inject_critical_persistent_tail
_CAPTURE = {}


def _sc1_tail(base_curve, segs, risk_target):
    """Substitui inject_critical_persistent_tail: ignora risk_target e lê só os parâmetros
    explícitos da receita corrente. Mesmos sorteios, na mesma ordem, que o v7."""
    tp = SC1_RECIPES[_CURRENT["rid"]]["tail"]
    out = base_curve.copy()
    if len(segs) == 0 or np.random.rand() >= tp["p"]:
        return out, False
    _, event_end = segs[-1]
    if event_end >= len(out):
        return out, False
    tail_floor = np.random.uniform(*tp["floor"])
    start_val = max(float(out[event_end - 1]), tail_floor, tp["start_level"])
    tail_len = len(out) - event_end
    if tail_len <= 0:
        return out, False
    decay = np.linspace(start_val, tail_floor, tail_len, dtype=np.float32)
    out[event_end:] = np.maximum(out[event_end:], decay)
    z = min(tp["final_zone"], len(out))
    out[-z:] = np.maximum(out[-z:], np.random.uniform(*tp["final_floor"]))
    return np.clip(out, 0, 1), True


G.inject_critical_persistent_tail = _sc1_tail
_HIST_GAZE = G.generate_eye_gaze_series


def _capture_gaze(state_names, base_curve, SENSOR_LEVEL):
    """Passa adiante sem alterar sorteios; captura a curva comportamental final (após a
    cauda), da qual o SC1 deriva o componente comportamental com suavização causal."""
    _CAPTURE["base"] = np.asarray(base_curve, dtype=np.float32).copy()
    return _HIST_GAZE(state_names, base_curve, SENSOR_LEVEL)


G.generate_eye_gaze_series = _capture_gaze


def causal_smooth(base: np.ndarray, k: int = SMOOTHING_FRAMES) -> np.ndarray:
    """behavioral[t] = média de base[max(0, t-k+1) .. t]; usa só o presente e o passado."""
    b = np.clip(np.asarray(base, dtype=np.float64), 0.0, 1.0)
    c = np.cumsum(np.r_[0.0, b])
    idx = np.arange(len(b))
    lo = np.maximum(0, idx - k + 1)
    return (c[idx + 1] - c[lo]) / (idx + 1 - lo)


def historical_centered_smooth(base: np.ndarray) -> np.ndarray:
    """Suavização histórica (centrada, NÃO causal) — só para comparação e testes."""
    y = np.clip(base.astype(np.float32), 0.0, 1.0)
    s = np.convolve(y, np.ones(3, dtype=np.float32) / 3.0, mode="same").astype(np.float32)
    s[0] = y[0]; s[-1] = y[-1]
    return np.clip(s, 0.0, 1.0)


def context_level(X: np.ndarray) -> np.ndarray:
    """Patamar contextual por quadro, derivado da situação (canais de X). Exclui o termo
    de cinto (gravidade de lesão; fora do escopo) e os acréscimos de evento."""
    c = np.zeros(len(X))
    for _, (col, val) in CONTEXT_TERMS.items():
        c += val * (X[:, col] > 0.5)
    return c


@dataclass
class Situation:
    recipe: str
    hist_category: str
    sc1_category: str
    progressive: bool
    X: np.ndarray
    behavioral: np.ndarray           # componente comportamental, suavização causal (com base)
    context: np.ndarray              # patamar contextual por quadro
    reference: np.ndarray            # escore de referência = clip(behavioral + context)
    meta: dict


def build_situation(recipe: str, persistent=PERSISTENT_CONTEXT) -> Situation:
    """Gera uma situação com o RNG global já semeado pelo chamador (como no E10)."""
    key = tuple(persistent)
    if key not in _RECIPES_RUN:
        _RECIPES_RUN[key] = sc1_recipes(persistent)
    recipes = _RECIPES_RUN["default"] if key == PERSISTENT_CONTEXT else _RECIPES_RUN[key]
    _CURRENT["rid"] = recipe
    _CAPTURE.clear()
    X, _, _y_hist_centered, _, meta = G.generate_episode(recipe, recipes, window=S.WINDOW_T,
                                                         SENSOR_LEVEL=S.SENSOR_LEVEL)
    _CURRENT["rid"] = None
    base = _CAPTURE.pop("base")
    meta = dict(meta, base_curve=base)
    y_beh = causal_smooth(base)
    ctx = context_level(X)
    ref = np.clip(y_beh + ctx, 0.0, 1.0)
    cat = HIST_RECIPES[recipe]["categoria"]
    return Situation(recipe, cat, SC1_CATEGORY[cat], bool(HIST_RECIPES[recipe].get("progressive")),
                     X, y_beh, ctx, ref, meta)


# --------------------------------------------------------------- D. referência de comunicação
@dataclass(frozen=True)
class CommunicationReference:
    requires_alert: bool
    onset: int                       # primeiro quadro fora de ESTADO_NORMAL (-1 se não houver)
    match_start: int                 # início do intervalo de correspondência
    match_end: int                   # fim (exclusivo) do intervalo de correspondência
    event_end: int                   # último quadro do segmento comportamental (-1)


def communication_reference(sit: Situation, T: int = S.WINDOW_T) -> CommunicationReference:
    """Depende só da situação (categoria e estados). Nunca recebe previsões ou braços."""
    req = sit.hist_category == "Critico"
    on = int(sit.meta.get("event_start", -1)); end = int(sit.meta.get("event_end", -1))
    if req:
        assert on >= 0
        return CommunicationReference(True, on, on, T, end)
    return CommunicationReference(False, on, -1, -1, end)


# --------------------------------------------------------------- C. previsão simulada e semente
OBS_NOISE_GAIN = 0.10                    # histórico; ruído branco, sem atraso
# Sementes reservadas ao teste final e à robustez (não abrir nesta etapa)
RESERVED_SEEDS = set(range(13001, 13021)) | set(range(13101, 13111))


def generate_seed_sc1(seed: int, personas: List[str] = None, n_trips: int = 20,
                      noise_gain: float = OBS_NOISE_GAIN, keep=False,
                      persistent=PERSISTENT_CONTEXT, allow_reserved=False):
    """Mesmo laço e mesmos quatro canais aleatórios de scenarios.generate_seed:
    receitas, situação (gerador), observação e resposta."""
    if seed in RESERVED_SEEDS and not allow_reserved:
        raise PermissionError(f"semente {seed} reservada ao teste final")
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
        omega = S.PERSONA_PROFILES[persona][0]
        for trip in range(n_trips):
            order = list(S.TRIP_SLOTS); rng_recipe.shuffle(order)
            for slot, cat in enumerate(order):
                recipe = S.SLOT_POOLS[cat][int(rng_recipe.integers(0, len(S.SLOT_POOLS[cat])))]
                child = int(gen_seeds[idx]); idx += 1
                np.random.seed(child); _random.seed(child)
                sit = build_situation(recipe, persistent)
                ref_p = np.clip(sit.reference * risk_mod, 0, 1)      # exposição da persona
                eps = rng_obs.standard_normal(S.WINDOW_T)
                p_sim = np.clip(ref_p + eps * noise_gain * (1.2 - omega), 0, 1)
                cr = communication_reference(sit)
                ep = S.Episode(persona=persona, trip=trip, slot=slot, recipe=recipe,
                               categoria=sit.hist_category, progressive=sit.progressive,
                               onset=cr.onset if cr.requires_alert else sit.meta.get("event_start", -1),
                               p_obs=p_sim, dx=S._dx_series(sit.X),
                               response_draw=float(rng_resp.uniform()))
                if keep:
                    ep.sit = sit; ep.ref_persona = ref_p; ep.eps = eps; ep.comm = cr
                data.episodes.append(ep)
                digest.update(p_sim.tobytes()); digest.update(ep.dx.tobytes())
                digest.update(np.float64(ep.response_draw).tobytes())
    data.exogenous_hash = digest.hexdigest()
    return data
