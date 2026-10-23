"""R1 — testes de propriedades do contrato do simulador revisado (r1/docs/R1_SPEC.md).

Usam apenas sementes de desenvolvimento (201–205) ou sementes sintéticas de teste
unitário (900xx); nunca as sementes de teste reservadas para a avaliação final.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

R1 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R1 / "sim"))
import scenarios_r1 as R  # noqa: E402
from experiments.e10_eaml import scenarios as S  # noqa: E402

PERS, NTR = ["P01", "P03", "P10"], 3


@pytest.fixture(scope="module")
def seeds():
    return {e: R.generate_seed_r1(201, e, PERS, NTR, keep_latent=True) for e in R.ENVS}


def test_E0_reproduces_frozen_generate_seed_bit_for_bit():
    a = S.generate_seed(201, PERS, NTR)
    b = R.generate_seed_r1(201, "E0", PERS, NTR)
    assert a.exogenous_hash == b.exogenous_hash
    for x, y in zip(a.episodes, b.episodes):
        assert (x.recipe, x.categoria, x.onset, x.progressive) == (y.recipe, y.categoria, y.onset, y.progressive)
        assert np.array_equal(x.p_obs, y.p_obs) and np.array_equal(x.dx, y.dx)


RISK_COUPLED = [9, 10, 12, 13, 14, 29, 30]   # canais do gerador derivados da curva (medido)


def test_independent_random_channels_preserved_across_envs(seeds):
    """Receitas, ruído e sorteios de resposta idênticos em todos os ambientes. Os atributos
    X são idênticos fora dos canais acoplados ao risco; dentro deles só mudam onde a curva
    limpa mudou (L02 entre v7 e v7.1). O latente contextual (E2–E4) não altera X."""
    base = seeds["E0"].episodes
    free = [c for c in range(base[0].X.shape[1]) if c not in RISK_COUPLED]
    for e, sd in seeds.items():
        for x, y in zip(base, sd.episodes):
            assert (x.recipe, x.slot, x.trip, x.persona) == (y.recipe, y.slot, y.trip, y.persona)
            assert np.array_equal(x.eps, y.eps) and x.response_draw == y.response_draw
            assert np.array_equal(x.X[:, free], y.X[:, free])
            if np.array_equal(x.y_clean, y.y_clean):
                assert np.array_equal(x.X, y.X) and np.array_equal(x.dx, y.dx)
            else:
                assert x.recipe == "L02"
    for x, y in zip(seeds["E1"].episodes, seeds["E2"].episodes):
        assert np.array_equal(x.X, y.X) and np.array_equal(x.dx, y.dx)


def test_labels_and_onset_do_not_depend_on_env_or_observation(seeds):
    base = seeds["E0"].episodes
    for sd in seeds.values():
        for x, y in zip(base, sd.episodes):
            assert (x.categoria, x.onset, x.progressive) == (y.categoria, y.onset, y.progressive)
    hi = R.generate_seed_r1(201, "E2", PERS, NTR, noise_gain=0.5)
    for x, y in zip(seeds["E2"].episodes, hi.episodes):
        assert (x.categoria, x.onset) == (y.categoria, y.onset)
        assert np.array_equal(x.dx, y.dx)


def test_latent_bounds(seeds):
    for sd in seeds.values():
        for ep in sd.episodes:
            assert np.all(ep.latent >= 0) and np.all(ep.latent <= 1)
            assert np.all(ep.p_obs >= 0) and np.all(ep.p_obs <= 1)


def _episodes(sd, recipe):
    return [e for e in sd.episodes if e.recipe == recipe]


def test_A_L02_peak_follows_declared_target_only_in_v7_1(seeds):
    t = R.gen_module("v7").RECIPES_BORDERLINE["L02"]["risk_target"]
    for e in _episodes(seeds["E1"], "L02"):
        assert abs(e.y_clean.max() - (t + 0.05)) < 0.02          # suavização de 3 quadros
    for e in _episodes(seeds["E0"], "L02"):
        assert e.y_clean.max() > 0.7                              # piso 0.75 no original


def test_A_does_not_change_C01_C04_or_any_other_recipe(seeds):
    for x, y in zip(seeds["E0"].episodes, seeds["E1"].episodes):
        if x.recipe != "L02":
            assert np.array_equal(x.y_clean, y.y_clean)


def test_risk_target_monotone_for_peak_families():
    g = R.gen_module("v7_1")
    for fam in ("low_bump", "peak_then_drop"):
        peaks = [float(np.max(g.curve_for_name(fam, 15, tg))) for tg in (0.3, 0.4, 0.5, 0.6)]
        assert all(b > a for a, b in zip(peaks, peaks[1:])), fam


def test_C_attention_latent_reflects_context_and_normal_without_context_stays_base(seeds):
    sd = seeds["E2"]
    for e in sd.episodes:
        ctx = R.ctx_no_seatbelt(R.gen_module("v7_1"), e.X, S.SENSOR_LEVEL)
        if e.categoria in ("Normal", "Atencao"):
            assert np.allclose(e.latent, np.clip(e.y_clean + ctx, 0, 1))
    for r in ("A01", "A02", "A03"):
        for e in _episodes(sd, r):
            assert e.latent.mean() > 0.12                         # contexto presente
    for e in _episodes(sd, "N01"):
        assert np.allclose(e.latent, e.y_clean)                   # rodovia, dia, livre


def test_C_excludes_seatbelt_term_and_E3_includes_it(seeds):
    g = R.gen_module("v7_1")
    for e in _episodes(seeds["E2"], "C03") + _episodes(seeds["E2"], "C07"):
        pre = slice(0, e.onset)
        assert e.latent[pre].max() < 0.35                         # sem +0.30 de cinto
    for e in _episodes(seeds["E3"], "C03") + _episodes(seeds["E3"], "C07"):
        assert e.latent[: e.onset].max() > 0.35                   # saída completa do gerador


def test_duration_and_onset_unchanged_by_revision(seeds):
    for x, y in zip(seeds["E0"].episodes, seeds["E2"].episodes):
        assert x.meta.get("event_start") == y.meta.get("event_start")
        assert x.meta.get("event_end") == y.meta.get("event_end")


def test_no_label_leakage_into_arm_inputs(seeds):
    """Os braços só recebem dx e p_obs: o Episode não expõe rótulo ao braço além do que
    arms.py já lê para registro. Verifica que arms.run_a2 não usa categoria/onset para decidir:
    trocar o rótulo não altera alertas."""
    from experiments.e10_eaml import arms
    import json, copy
    spec = json.loads((R.ART / "experiments/e10_eaml/outputs/spec_e10.json").read_text(encoding="utf-8"))
    sd = seeds["E2"]; sd2 = copy.deepcopy(sd)
    for e in sd2.episodes:
        e.categoria = "Normal"; e.onset = -1; e.progressive = False
    a = [r["alerts"] for r in arms.run_a2(sd, spec["a2_config"], spec["mheg_config"])]
    b = [r["alerts"] for r in arms.run_a2(sd2, spec["a2_config"], spec["mheg_config"])]
    assert a == b
    a1 = [r["alerts"] for r in arms.run_a1(sd, spec["a1_candidate"], spec["mheg_config"])]
    b1 = [r["alerts"] for r in arms.run_a1(sd2, spec["a1_candidate"], spec["mheg_config"])]
    assert a1 == b1
