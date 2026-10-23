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
    for e in sd.episodes:
        m = e.sit.meta; seq = sc1.sc1_sequence(e.recipe)
        has_ev = any(n != "ESTADO_NORMAL" for n, _, _ in seq)
        assert (m["event_start"] >= 0) == has_ev
        if has_ev and e.sit.hist_category != "Critico":
            beh = e.sit.behavioral
            # suavização causal: nada muda antes do onset; efeito até event_end+2
            out = np.r_[0:m["event_start"], min(96, m["event_end"] + 3):96]
            assert np.allclose(beh[out], sc1.BASE_LEVEL)


# ---------------------------------------------------------------- causalidade
def test_smoothing_is_causal():
    rng = np.random.default_rng(0)
    b = rng.uniform(0, 1, 96)
    y = sc1.causal_smooth(b)
    for t in (0, 1, 2, 40, 95):
        b2 = b.copy(); b2[t + 1:] = rng.uniform(0, 1, 95 - t)
        assert np.array_equal(sc1.causal_smooth(b2)[:t + 1], y[:t + 1])
    assert np.isclose(y[10], b[8:11].mean()) and y[0] == b[0] and np.isclose(y[1], b[:2].mean())


def test_no_rise_before_onset(sd):
    for e in sd.episodes:
        on = e.sit.meta["event_start"]
        if on > 0:
            assert np.allclose(e.sit.behavioral[:on], sc1.BASE_LEVEL)
            assert np.allclose(e.sit.reference[:on], np.clip(sc1.BASE_LEVEL + e.sit.context[:on], 0, 1))


# ---------------------------------------------------------------- cauda persistente
def test_tail_parameters_explicit_and_identical_to_v7():
    import importlib.util
    for rid, spec in sc1.SC1_RECIPES.items():
        crit = sc1.HIST_RECIPES[rid]["categoria"] == "Critico"
        assert ("tail" in spec) == crit
    for rid in ("C01", "C04", "C06", "C10"):
        rt = sc1.HIST_RECIPES[rid]["risk_target"]
        for child in range(200):
            base = np.full(96, 0.05, dtype=np.float32); base[30:50] = np.linspace(0.2, 0.9, 20)
            segs = [(30, 50)]
            np.random.seed(child); a = sc1._HIST_TAIL(base, segs, rt)
            sc1._CURRENT["rid"] = rid; np.random.seed(child); b = sc1._sc1_tail(base, segs, rt)
            sc1._CURRENT["rid"] = None
            assert a[1] == b[1] and np.array_equal(a[0], b[0])
    bad = copy.deepcopy(sc1.SC1_RECIPES); bad["C01"]["tail"]["extra"] = 1
    with pytest.raises(AssertionError):
        sc1.validate_recipes(bad)


def test_tail_parameter_has_effect(monkeypatch):
    rec = copy.deepcopy(sc1.SC1_RECIPES)
    for r in rec.values():
        if "tail" in r:
            r["tail"]["p"] = 1.0
    monkeypatch.setattr(sc1, "SC1_RECIPES", rec)
    s = situation("C01")
    assert s.meta["persistent_tail"] == 1
    assert s.meta["base_curve"][-6:].min() >= 0.16 - 1e-6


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
        assert s.reference[:on].max() <= sc1.BASE_LEVEL + 0.10 + 1e-6      # base + chuva, sem +0.30


def test_recipe_table_context_matches_executed(sd):
    import importlib.util
    spec = importlib.util.spec_from_file_location("sc1_recipe_table", ROOT / "sc1/diagnostics/recipe_table.py")
    rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)
    seen = set()
    for e in sd.episodes:
        assert np.allclose(rt.executed_context_per_frame(e.recipe), sc1.context_level(e.sit.X))
        seen.add(e.recipe)
    for rid in set(sc1.SC1_RECIPES) - seen:                 # receitas não sorteadas na amostra
        assert np.allclose(rt.executed_context_per_frame(rid), sc1.context_level(situation(rid).X))
    rows = {r["ID"]: r for r in rt.build_rows()}
    assert "noite" in rows["C02"]["contexto_executado"] and "→" not in rows["C02"]["contexto_executado"]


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
            assert diff == []
            # mesma curva comportamental (inclusive a cauda): a suavização centrada histórica
            # aplicada à curva capturada reproduz bit a bit o y_frame_clean do E0
            assert np.array_equal(sc1.historical_centered_smooth(a.sit.meta["base_curve"]), b.y_clean)
        assert np.array_equal(a.sit.behavioral, sc1.causal_smooth(a.sit.meta["base_curve"]))


def test_reserved_test_seeds_are_locked():
    with pytest.raises(PermissionError):
        sc1.generate_seed_sc1(13001, PERS, 1)
