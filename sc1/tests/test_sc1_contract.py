"""SC1 — testes do contrato (sc1/docs/SC1_SPEC.md). Só sementes de desenvolvimento."""
import copy
import json
import random as _random
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "sc1" / "sim"), str(ROOT / "r1" / "sim"), str(ROOT / "artifact")]
import sc1  # noqa: E402
import scenarios_r1 as R  # noqa: E402
from experiments.e10_eaml import arms  # noqa: E402

PERS, NTR, SEED = ["P01", "P05", "P10"], 6, 201
COUPLED = [9, 10, 12, 13, 14, 29, 30]


@pytest.fixture(scope="module")
def sd():
    return sc1.generate_seed_sc1(SEED, PERS, NTR, keep=True)


@pytest.fixture(scope="module")
def hist():
    return R.generate_seed_r1(SEED, "E0", PERS, NTR, keep_latent=True)


def eps_of(sd, rid):
    return [e for e in sd.episodes if e.recipe == rid]


def situation(rid, child=12345, persistent=sc1.PERSISTENT_CONTEXT):
    np.random.seed(child); _random.seed(child)
    return sc1.build_situation(rid, persistent)


# ---------------------------------------------------------------- parâmetros
def test_no_silently_ignored_parameters():
    assert sc1.validate_recipes()
    bad = copy.deepcopy(sc1.SC1_RECIPES); bad["L02"]["event"]["intensity"] = 0.5
    with pytest.raises(AssertionError):
        sc1.validate_recipes(bad)
    bad = copy.deepcopy(sc1.SC1_RECIPES); bad["A01"]["event"] = dict(shape="bump", peak=0.2)
    with pytest.raises(AssertionError):
        sc1.validate_recipes(bad)               # Atenção não tem segmento comportamental


@pytest.mark.parametrize("rid", ["L01", "L02", "L03", "C01", "C04"])
def test_peak_parameter_has_effect_and_is_monotone(rid, monkeypatch):
    peaks = []
    for pk in (0.30, 0.40, 0.50, 0.60):
        rec = copy.deepcopy(sc1.SC1_RECIPES); rec[rid]["event"]["peak"] = pk
        monkeypatch.setattr(sc1, "SC1_RECIPES", rec)
        peaks.append(situation(rid).behavioral.max())
    assert all(b > a for a, b in zip(peaks, peaks[1:]))


@pytest.mark.parametrize("rid", ["L01", "L02", "L03", "C01", "C04"])
def test_peak_after_smoothing_close_to_declared(rid):
    pk = min(1.0, sc1.SC1_RECIPES[rid]["event"]["peak"])
    got = situation(rid).behavioral.max()
    # kernel de 3 quadros: reduz o pico de pulsos curtos (C01, 13 quadros) em até ~0.04
    assert pk - 0.05 <= got <= pk + 1e-6


def test_progressive_peak_within_declared_range():
    for rid in ("C05", "C06", "C07", "C08", "C09", "C10"):
        ev = sc1.SC1_RECIPES[rid]["event"]
        for child in range(20):
            b = situation(rid, child).behavioral
            assert b.max() <= ev["peak_hi"] + 0.05 + 1e-6   # jitter histórico ~N(0, 0.03)


# ---------------------------------------------------------------- tempo
def test_onset_duration_and_transitions(sd):
    import importlib.util
    spec = importlib.util.spec_from_file_location("rt", ROOT / "sc1/diagnostics/recipe_table.py")
    for e in sd.episodes:
        m = e.sit.meta; seq = sc1.sc1_sequence(e.recipe)
        has_ev = any(n != "ESTADO_NORMAL" for n, _, _ in seq)
        assert (m["event_start"] >= 0) == has_ev
        if has_ev and e.sit.hist_category != "Critico":
            beh = e.sit.behavioral
            out = np.r_[0:max(0, m["event_start"] - 1), min(96, m["event_end"] + 2):96]
            assert np.allclose(beh[out], sc1.BASE_LEVEL)        # base fora do evento (±suavização)


# ---------------------------------------------------------------- contexto
def test_context_counted_once_and_behavioral_independent_of_context(sd):
    for e in sd.episodes:
        s = e.sit
        unsat = (s.behavioral + s.context) <= 1.0
        assert np.allclose((s.reference - s.behavioral)[unsat], s.context[unsat])
        assert np.allclose(s.context, sc1.context_level(s.X))
    for rid in ("C02", "C06", "C10", "A03", "C03"):
        a = situation(rid, 7, sc1.PERSISTENT_CONTEXT); b = situation(rid, 7, ())
        assert np.array_equal(a.behavioral, b.behavioral)    # contexto não entra no comportamental


def test_attention_plateau_from_context_without_behavior(sd):
    for rid, val in (("A01", 0.15), ("A02", 0.24), ("A03", 0.22)):
        for e in eps_of(sd, rid):
            assert np.allclose(e.sit.reference, val)            # patamar durante todo o episódio
            assert e.sit.meta["event_start"] == -1


def test_category_ordering_of_reference_levels(sd):
    lvl = {}
    for e in sd.episodes:
        lvl.setdefault(e.recipe, []).append(e.sit.reference.max())
    mx = lambda rs: max(max(lvl[r]) for r in rs if r in lvl)
    mn = lambda rs: min(min(lvl[r]) for r in rs if r in lvl)
    assert mx(["N01", "N02", "N03"]) < mn(["A01", "A02", "A03"])
    assert mx(["A01", "A02", "A03"]) < mn(["L01", "L02", "L03"])
    assert mx(["L01", "L02", "L03"]) < mn([f"C{i:02d}" for i in range(1, 11)])


def test_seatbelt_term_excluded():
    for rid in ("C03", "C07"):
        s = situation(rid)
        on = s.meta["event_start"]
        # a suavização de 3 quadros antecipa a subida em 1 quadro: verifica até onset-1
        assert s.reference[:on - 1].max() <= sc1.BASE_LEVEL + 0.10 + 1e-6   # base + chuva
        assert s.reference[on - 1] < 0.35                                   # sem +0.30 de cinto


def test_persistent_weather_and_light():
    for rid in ("C02", "C06", "C10"):
        assert np.allclose(situation(rid).context, 0.07)
        assert situation(rid, persistent=()).context[-1] == 0.0          # modelagem histórica


# ---------------------------------------------------------------- limites
def test_bounds_and_saturation_reported(sd):
    for e in sd.episodes:
        assert np.all((e.sit.reference >= 0) & (e.sit.reference <= 1))
        assert np.all((e.p_obs >= 0) & (e.p_obs <= 1))


def test_motion_guard_would_be_noop():
    for rid in sc1.SC1_RECIPES:
        s = situation(rid)
        assert np.all(s.X[:, 11] * 150.0 > 1.0)   # nenhum quadro parado: guarda histórica inócua


# ---------------------------------------------------------------- referência de comunicação
def test_communication_reference_depends_only_on_situation(sd):
    hi = sc1.generate_seed_sc1(SEED, PERS, NTR, noise_gain=0.5, keep=True)
    for a, b in zip(sd.episodes, hi.episodes):
        assert a.comm == b.comm
        assert a.comm.requires_alert == (a.sit.sc1_category == "Crítico")
        if a.comm.requires_alert:
            assert a.comm.match_start == a.comm.onset == a.sit.meta["event_start"]
            assert a.comm.match_end == 96


def test_no_label_leakage_into_arms(sd):
    spec = json.loads((ROOT / "artifact/experiments/e10_eaml/outputs/spec_e10.json").read_text(encoding="utf-8"))
    sd2 = copy.deepcopy(sd)
    for e in sd2.episodes:
        e.categoria, e.onset, e.progressive = "Normal", -1, False
    for run, cfg in ((arms.run_a1, spec["a1_candidate"]), (arms.run_a2, spec["a2_config"])):
        assert [r["alerts"] for r in run(sd, cfg, spec["mheg_config"])] == \
               [r["alerts"] for r in run(sd2, cfg, spec["mheg_config"])]


# ---------------------------------------------------------------- reprodutibilidade e canais
def test_reproducible(sd):
    assert sc1.generate_seed_sc1(SEED, PERS, NTR).exogenous_hash == sd.exogenous_hash


def test_random_channels_and_situation_match_history(sd, hist):
    for a, b in zip(sd.episodes, hist.episodes):
        assert (a.recipe, a.persona, a.trip, a.slot) == (b.recipe, b.persona, b.trip, b.slot)
        assert np.array_equal(a.eps, b.eps) and a.response_draw == b.response_draw
        diff = np.where((a.sit.X != b.X).any(0))[0].tolist()
        if a.recipe == "L02":
            assert set(diff) <= set(COUPLED)
        elif a.recipe in ("C02", "C06", "C10"):
            assert set(diff) <= {20}                 # só o sinal de noite na cauda
        else:
            assert diff == [] and np.array_equal(a.sit.behavioral, b.y_clean)


def test_reserved_test_seeds_are_locked():
    with pytest.raises(PermissionError):
        sc1.generate_seed_sc1(13001, PERS, 1)
