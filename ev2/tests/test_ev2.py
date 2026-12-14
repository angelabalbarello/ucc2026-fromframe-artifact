"""EV2 tests (EV2_PROTOCOL.md §7). Fast unit tests run by default; tests marked `slow`
generate only the retired integration seed 14001 (mode "integration", decision P6) and
never touch development-selection, final or reserved seeds.
Run: python -m pytest -q ev2/tests            (add -m "not slow" for the fast subset)
"""
import dataclasses
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import arms as A  # noqa: E402
import evmetrics as M  # noqa: E402
import gates as GT  # noqa: E402
import plan as P  # noqa: E402
import seeds as SEEDS  # noqa: E402
import stats as ST  # noqa: E402
from edge_runtime import EAML, MHEGScheduler, OSSLayer  # noqa: E402  (historical runtime)
from edge_runtime.mheg import MHEGDecision  # noqa: E402

B0 = P.b0_cfg()
POL = A.m_policy(B0)


class _Mheg:
    def __init__(self):
        self.requests = 0; self._force_requested = False

    def request_force_compute(self):
        self.requests += 1; self._force_requested = True


def feed(eaml_factory, flags, ps):
    m = _Mheg(); ossl = OSSLayer(POL); e = eaml_factory(m); out = []
    for t, (c, p) in enumerate(zip(flags, ps)):
        d = MHEGDecision(bool(c), "test", 0.0, 0.0, 0)
        ev = ossl.materialize(t, d, p_t=p, entropy_t=0.5, confidence_t=0.95) if c else ossl.materialize(t, d)
        out.append(e.step(ev))
    return out, m, e


# ------------------------------------------------------------------ B0 configuration
def test_b0_imported_from_ev1_selection_is_m108_w4():
    assert B0 == {"theta_on": 0.70, "amax": 3, "gap": 2, "endp": 1, "esc": 0.10, "W": 4}
    assert POL.window_w == 4 and POL.min_realert_gap == 20 and POL.end_persistence == 10
    assert POL.max_alerts_per_trip == 3 and abs(POL.theta_off - 0.67) < 1e-12
    assert POL.top_k == 3 and POL.theta_episode == 0.70 and POL.m_persistence == 3
    assert abs(POL.tau_delta - 0.004973) < 1e-6 and POL.tau_h == 0.60 and POL.max_skip == 8


def test_b0_uses_historical_runtime_without_corrected_mode():
    assert not hasattr(POL, "refresh_age_mode")          # historical EdgePolicy (d8079fd)
    assert P.arms()["B0"]["eaml"] is None                 # historical EAML class
    assert P.arms()["C_age"]["eaml"] == {"refresh_age": "since_last_compute"}


# ------------------------------------------------------------------ truncated age / C_age
def test_truncated_age_never_refreshes_with_w4_but_c_age_does():
    flags = [True] + [False] * 20; ps = [0.95] * 21
    _, mh, _ = feed(lambda m: A.EAMLx(POL, m), flags, ps)
    assert mh.requests == 0
    decs, mc, _ = feed(lambda m: A.EAMLx(POL, m, refresh_age="since_last_compute"), flags, ps)
    assert mc.requests > 0
    assert next(d.t for d in decs if d.action == "force_compute_before_alert") == POL.max_skip_safe + 1


def test_eamlx_without_hooks_equals_historical_eaml_on_random_sequences():
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(1, 40)
        flags = [True] + [rng.random() < 0.35 for _ in range(n - 1)]
        ps = [rng.choice([rng.random(), 0.9, 0.9, 0.72]) for _ in range(n)]
        a, _, _ = feed(lambda m: EAML(POL, m), flags, ps)
        b, _, _ = feed(lambda m: A.EAMLx(POL, m), flags, ps)
        assert [(d.action, d.episode_risk, d.guard_blocks) for d in a] == \
               [(d.action, d.episode_risk, d.guard_blocks) for d in b]


# ------------------------------------------------------------------ ranking, ties, shared origin, short windows
class _It:
    def __init__(self, t, p, src=None):
        self.t = t; self.p = p; self.src = src


def _items(spec, t_now):
    from edge_runtime.ossl import OSSummary, ZState
    out = []
    for t, p, src in spec:
        if src is None:
            out.append(ZState(t=t, p=p, level="Alert", entropy=0.5, delta_x=0.0, confidence=0.95))
        else:
            out.append(OSSummary(t=t, infer_status="reuse", reused_from=src, elapsed_since_compute=t - src,
                                 delta_x=0.0, max_delta_since_last_compute=0.0, entropy_carried=0.5,
                                 carried_p=p, confidence_decay=0.9, cheap_risk_proxy=p,
                                 trigger_margin_delta=-1.0, trigger_margin_entropy=-0.1,
                                 suppression_count=t - src, suppression_quality="safe"))
    return out


def test_ranking_ties_older_first_and_newest_first_sensitivity():
    its = _items([(10, 0.9, None), (11, 0.9, 10), (12, 0.9, 10), (13, 0.5, None)], 13)
    raw = [0.9, 0.9, 0.9, 0.5]
    assert [i.t for i in A.ranked(its, raw)] == [10, 11, 12, 13]
    assert [i.t for i in A.ranked_newest_first(its, raw)] == [12, 11, 10, 13]


def test_shared_origin_counts_each_copy_and_one_source():
    its = _items([(10, 0.9, None), (11, 0.9, 10), (12, 0.9, 10), (13, 0.2, 10)], 13)
    a = A.audit_alert(13, its, [0.9, 0.9, 0.9, 0.2], 0.75, 0.75)
    assert a["dsr2_raw"] == 1 and a["dsr1_raw"] == 1 and a["n_sources_top3"] == 1
    assert a["dom_copy"] == 0 and a["tie_top3"] == 0           # 3rd and 4th values differ


def test_tie_at_top3_boundary_is_flagged():
    its = _items([(10, 0.9, None), (11, 0.8, None), (12, 0.7, None), (13, 0.7, 12)], 13)
    a = A.audit_alert(13, its, [0.9, 0.8, 0.7, 0.7], 0.25, 0.25)
    assert a["tie_top3"] == 1 and a["dsr2_raw"] == 0 and a["dsr1_raw"] == 0   # older (computed) wins the tie


def test_short_window_uses_min3_and_is_flagged():
    its = _items([(0, 0.9, None), (1, 0.9, 0)], 1)
    a = A.audit_alert(1, its, [0.9, 0.9], 0.5, 0.5)
    assert a["short_window"] and a["n_win"] == 2 and a["dsr1_raw"] == 1 and a["dsr2_raw"] == 0


def test_dsr_counts_match_independent_implementation():
    rng = random.Random(11)
    recs = []
    for k in range(200):
        n = rng.randint(1, 4)
        spec = [(t, round(rng.choice([0.9, 0.8, rng.random()]), 3), None if rng.random() < 0.5 or t == 0 else 0)
                for t in range(n)]
        its = _items(spec, n - 1)
        a = A.audit_alert(n - 1, its, [s[1] for s in spec], 0.0, 0.0)
        # independent: sort by (-p, t) and count copies in the first min(3, n)
        top = sorted(spec, key=lambda s: (-s[1], s[0]))[:min(3, n)]
        copies = sum(1 for s in top if s[2] is not None)
        assert a["dsr2_raw"] == int(copies >= 2) and a["dsr1_raw"] == int(copies >= 1)


# ------------------------------------------------------------------ I4 request semantics
def _i4(flags, ps, age=2):
    return feed(lambda m: A.EAMLx(POL, m, i4_age=age), flags, ps)


def test_i4_requests_once_serves_at_t_plus_1_and_copies_remain():
    flags = [True, False, False, False, True, False]   # t=4 is the served computation
    ps = [0.95, 0.95, 0.95, 0.95, 0.80, 0.80]
    decs, m, e = _i4(flags, ps)
    assert decs[3].guard_blocks == ("i4_copy_dominance",)   # copies of source 0 with age 3 > 2
    assert e.c["i4_requests"] == 1 and e.c["i4_served"] == 1
    # after the served computation, the old copies (value 0.95 > 0.80) are still in the top-3:
    # hold continues, no renewal for the same offending source set
    assert decs[4].guard_blocks == ("i4_copy_dominance",) and e.c["i4_renew_skipped"] >= 1
    assert m.requests == 1


def test_i4_request_on_last_frame_is_unserved_by_boundary():
    flags = [True, False, False, False]; ps = [0.95] * 4
    _, _, e = _i4(flags, ps)
    assert e.i4_pending is not None                          # runner records unserved_boundary


def test_guard_advances_exactly_once_per_frame_with_holds():
    """Runner contract: the guard clock moves once per frame whether or not it is consulted."""
    import families as FAM
    g = FAM.make_guard(B0); e = A.EAMLx(POL, None, i4_age=1); e.guard = g
    ossl = OSSLayer(POL); since = []
    for t, c in enumerate([True, False, False, False, False, True, False]):
        d = MHEGDecision(c, "test", 0.0, 0.0, 0)
        ev = ossl.materialize(t, d, p_t=0.95, entropy_t=0.5, confidence_t=0.95) if c else ossl.materialize(t, d)
        before = g._since_last
        dec = e.step(ev)
        if g._since_last == before:
            FAM.tick(g, dec.episode_risk)
        since.append(g._since_last)
    diffs = [b - a for a, b in zip(since, since[1:])]
    assert all(x in (1,) or since[i + 1] == 0 for i, x in enumerate(diffs))


# ------------------------------------------------------------------ I5 causality and RNG
def test_i5_uses_only_last_computed_p():
    m = A.RiskSkipMHEG(POL, max_skip_risk=2, q=0.7)
    assert m.decide(0.0, 1.0).compute            # frame 0
    m.note_compute(0.9)                          # last COMPUTED p is high -> max_skip 2
    seq = [m.decide(0.0, 0.0).compute for _ in range(6)]
    assert seq == [False, False, True, False, False, True]
    m2 = A.RiskSkipMHEG(POL, max_skip_risk=2, q=0.7); m2.decide(0.0, 1.0); m2.note_compute(0.1)
    assert [m2.decide(0.0, 0.0).compute for _ in range(9)] == [False] * 8 + [True]


def test_random_control_rng_is_exogenous_and_reproducible():
    r1 = A.control_rng(14001, "P03", 2, 5).random(50); r2 = A.control_rng(14001, "P03", 2, 5).random(50)
    r3 = A.control_rng(14001, "P03", 2, 6).random(50)
    assert np.array_equal(r1, r2) and not np.array_equal(r1, r3)
    m = A.RandomForceMHEG(POL, 1.0, A.control_rng(1, "P01", 0, 0))
    assert m.decide(0.0, 0.0).trigger_reason == "force_compute" and m.random_requests == 1


# ------------------------------------------------------------------ seeds and cache protection
def test_seed_guard_refuses_final_reserved_and_unknown():
    for s in (15001, 15020, 16001, 16010):
        with pytest.raises(SEEDS.SeedAccessError):
            SEEDS.check(s, "dev")
        with pytest.raises(SEEDS.SeedAccessError):
            SEEDS.check(s, "final")                   # no token
    for s in (13101, 13110):
        for mode in ("dev", "reanalysis", "final"):
            with pytest.raises(SEEDS.SeedAccessError):
                SEEDS.check(s, mode)
    with pytest.raises(SEEDS.SeedAccessError):
        SEEDS.check(99999, "reanalysis")
    SEEDS.check(14002, "dev"); SEEDS.check(14011, "dev"); SEEDS.check(13005, "reanalysis")
    assert all(not v for v in SEEDS.overlaps().values())


def test_stream_refuses_final_seed_even_with_a_cache_file(tmp_path, monkeypatch):
    import stream as STR
    monkeypatch.setattr(STR, "CACHE", tmp_path)
    f = tmp_path / f"sc1_15001_{STR.generator_hash()[:16]}.pkl"
    f.write_bytes(b"poison")                          # would crash if it were read
    called = []
    monkeypatch.setattr(STR, "_sc1", lambda: called.append(1))
    with pytest.raises(SEEDS.SeedAccessError):
        STR.stream(15001, mode="dev")
    with pytest.raises(SEEDS.SeedAccessError):
        STR.stream(15001, mode="final")
    assert called == []


def test_final_runner_refuses_before_freeze(monkeypatch):
    import run_final as RF
    with pytest.raises(SystemExit) as e:
        RF.preconditions("nominal")
    assert "freeze" in str(e.value)


def test_freeze_refuses_while_readiness_items_are_false(tmp_path, monkeypatch):
    import freeze as FZ
    f = tmp_path / "ready.json"
    f.write_text(json.dumps({"items": {"a": True, "b": False}}), encoding="utf-8")
    monkeypatch.setattr(FZ, "READY", f)
    _, missing = FZ.readiness()
    assert missing == ["b"]
    monkeypatch.setattr(sys, "argv", ["freeze.py", "--check"])
    with pytest.raises(SystemExit) as e:
        FZ.main()
    assert "readiness items not satisfied: b" in str(e.value)


# ------------------------------------------------------------------ metrics and statistics
def _cl(persona, seed, **kw):
    c = {k: 0.0 for k in M.COUNTERS}; c.update(kw); return dict(persona=persona, seed=seed, **c)


def test_zero_alerts_rate_is_na_and_gate_fails():
    a = [_cl(f"P{i}", 1, n_trips=20, n_required=40, n_detected=40, n_req_abrupt=20, n_det_abrupt=20,
             n_req_prog=20, n_det_prog=20, tta_sum=40.0, tta_sum_abrupt=20.0, tta_sum_prog=20.0,
             n_executions=100.0) for i in range(12)]
    assert M.point(a)["sar12"] is None and M.point(a)["dsr2_raw"] is None
    r = ST.bootstrap(a, a, ("sar12",), reps=200)["sar12"]
    assert r["undefined_share"] == 1.0 and ST.upper_one_sided(r) is None
    ev = GT.evaluate(a, a, "sar12", reps=200)
    assert not ev["admissible"] and "G-prim" in ev["failed"]


def test_bootstrap_recovers_known_difference():
    rng = np.random.default_rng(5)
    a, b = [], []
    for i in range(240):
        n = 50
        a.append(_cl(f"P{i % 12}", 100 + i // 12, n_alerts=n, n_stale12=float(rng.binomial(n, 0.02))))
        b.append(_cl(f"P{i % 12}", 100 + i // 12, n_alerts=n, n_stale12=float(rng.binomial(n, 0.05))))
    r = ST.bootstrap(a, b, ("sar12",), reps=4000)["sar12"]
    lo, hi = ST.ci_two_sided(r)
    assert lo < -0.03 < hi and ST.upper_one_sided(r) < 0
    # ratio of sums, not mean of ratios
    s = M.summed(a); assert abs(r["point"] - (s["n_stale12"] / s["n_alerts"] - M.summed(b)["n_stale12"] / M.summed(b)["n_alerts"])) < 1e-12


def test_one_sided_95_bound_matches_normal_approximation():
    rng = np.random.default_rng(8)
    x = rng.normal(1.0, 0.1, 200000)
    r = dict(reps=x, undefined_share=0.0)
    assert abs(ST.upper_one_sided(r) - (1.0 + 1.6448536 * 0.1)) < 0.003
    assert abs(GT.CFG["gates"]["z_one_sided_95"] - 1.6448536269514722) < 1e-12


def test_selection_tie_break():
    rows = [dict(cfg_id="I2_1", admissible=True, primary_point=0.01, executions_per_trip=500, tta_ef=1.0),
            dict(cfg_id="I2_0", admissible=True, primary_point=0.01, executions_per_trip=500, tta_ef=1.0),
            dict(cfg_id="I2_2", admissible=False, primary_point=0.0, executions_per_trip=400, tta_ef=0.5)]
    assert GT.select(rows)["cfg_id"] == "I2_0"
    assert GT.select([dict(r, admissible=False) for r in rows]) is None


def test_combination_rules():
    assert GT.combine({"I1": {"fresh_w": 12}, "I2": None}) is None
    c = GT.combine({"I1": {"fresh_w": 12}, "I2": {"alpha": 0.5}, "I5": {"max_skip_risk": 2, "q": 0.7}})
    assert c["eaml"] == {"fresh_w": 12, "alpha": 0.5} and c["mheg"]["kind"] == "risk_skip"


def test_grid_sizes_are_declared_not_equalised():
    sizes = {h: len(v["grid"]) for h, v in P.CFG["interventions"].items()}
    assert sizes == {"I1": 1, "I2": 3, "I3": 3, "I4": 3, "I5": 4} and sum(sizes.values()) == 14


# ------------------------------------------------------------------ integration on ONE development seed
@pytest.mark.slow
def test_b0_instrumented_equals_ev1_runner_and_c_age_differs_on_dev_seed():
    import stream as STR
    st = STR.stream(14001, mode="integration")
    cat = P.arms()
    hist = A.FAM.run_m(st, cat["B0"]["cfg"])
    b0 = A.run_m(st, cat["B0"])
    keys = ("alerts", "ev", "computed", "forced", "forced_not_otherwise")
    assert all(all(x[k] == y[k] for k in keys) for x, y in zip(b0, hist))
    assert sum(r["forced"] for r in b0) == 0             # historical W4: refresh unreachable
    nohook = A.run_m(st, dict(cat["B0"], eaml={}))
    assert all(all(x[k] == y[k] for k in keys) for x, y in zip(nohook, b0))
    cage = A.run_m(st, cat["C_age"])
    assert sum(r["ev2"]["hist_force_requests"] for r in cage) > 0


@pytest.mark.slow
def test_historical_a2_w8_trace_t92_is_copy_dominated_but_not_sar12_stale():
    """Paper Table III (A2/W8, seed 3001 reanalysis, P02 trip 1 slot 9): the re-alert at t=92
    is counted by DSR2 (top-3 raw values are copies) and NOT by SAR12 (rho12 = 5/12)."""
    import historical_trace as HT
    r = HT.a2_trace_audit()
    a, d = r["audit"], r["decision"]
    assert r["recipe"] == "C10" and r["onset"] == 40
    assert abs(d.episode_risk - 1.0) < 1e-12 and abs(d.reused_ratio - 0.375) < 1e-12
    assert abs(a["rho12"] - 5 / 12) < 1e-6 and a["rho12"] <= 0.60          # not SAR12-stale
    assert a["dsr2_raw"] == 1 and a["dsr1_raw"] == 1                      # copy-dominated
    assert [x[0] for x in a["top3_raw"]] == [85, 86, 87] and all(x[2] == 1 for x in a["top3_raw"])


def test_seed_level_bootstrap_keeps_personas_of_a_seed_together():
    a = [_cl(f"P{p}", s, n_alerts=10.0, n_stale12=float(s % 3)) for s in range(1, 11) for p in range(12)]
    W = ST.seed_weights(a, 50, np.random.default_rng(1))
    for row in W:                      # all 12 personas of a seed share the same weight
        for s in range(10):
            assert len(set(row[s * 12:(s + 1) * 12])) == 1
    r = ST.bootstrap_by_seed(a, None, ("sar12",), reps=500, kind="level")["sar12"]
    assert r["undefined_share"] == 0 and ST.ci_two_sided(r) is not None


# --------------------------------------------------------------- P6 and A-OSC-SC1 (P1)
def test_retired_seed_14001_only_in_integration_mode():
    with pytest.raises(SEEDS.SeedAccessError):
        SEEDS.check(14001, "dev")
    SEEDS.check(14001, "integration")
    for s in (14002, 14011, 15001, 16001, 13101):
        with pytest.raises(SEEDS.SeedAccessError):
            SEEDS.check(s, "integration")
    assert 14001 not in SEEDS.DEV and 14011 in SEEDS.DEV and len(SEEDS.DEV) == 10


def test_final_seeds_are_bound_to_their_scenario():
    tok = SEEDS._FINAL_TOKEN
    SEEDS.check(15001, "final", tok, "nominal"); SEEDS.check(16001, "final", tok, "aosc_sc1")
    with pytest.raises(SEEDS.SeedAccessError):
        SEEDS.check(15001, "final", tok, "aosc_sc1")
    with pytest.raises(SEEDS.SeedAccessError):
        SEEDS.check(16001, "final", tok, "nominal")
    with pytest.raises(SEEDS.SeedAccessError):
        SEEDS.check(14002, "dev", None, "other")


def test_stress_stream_refuses_final_seed_even_with_a_cache_file(tmp_path, monkeypatch):
    import stream as STR
    monkeypatch.setattr(STR, "CACHE", tmp_path)
    for s in (15001, 16001):
        (tmp_path / f"aosc_{s}_{STR.generator_hash('aosc_sc1')[:16]}.pkl").write_bytes(b"poison")
    import aosc_sc1 as AO
    called = []
    monkeypatch.setattr(AO, "generate_seed_aosc", lambda *a, **k: called.append(1))
    for s in (15001, 16001):
        for mode in ("dev", "final", "integration"):
            with pytest.raises(SEEDS.SeedAccessError):
                STR.stream(s, mode=mode, scenario="aosc_sc1")
    assert called == []


def test_stress_generator_hash_differs_from_nominal_and_tracks_parameters(monkeypatch):
    import stream as STR
    g0, g1 = STR.generator_hash("nominal"), STR.generator_hash("aosc_sc1")
    assert g0 != g1 and STR.generator_hash() == g0
    monkeypatch.setattr(STR, "aosc_params", lambda: dict(amp=0.2, period=24))
    assert STR.generator_hash("aosc_sc1") != g1


def test_oscillation_is_identity_at_zero_and_respects_onset():
    import aosc_sc1 as AO
    rng = np.random.default_rng(3)
    ref = rng.uniform(0, 1, 96)
    assert np.array_equal(AO.apply_oscillation(ref, True, 40, 0.0, 24, 1.0), ref)
    out = AO.apply_oscillation(ref, True, 40, 0.3, 24, 1.0)
    assert np.array_equal(out[:40], ref[:40]) and not np.array_equal(out[40:], ref[40:])
    assert out.min() >= 0.0 and out.max() <= 1.0
    fac = AO.oscillation_factor(96, 0.3, 24, 1.0)
    assert np.allclose(out[40:], np.clip(ref[40:] * fac[40:], 0, 1))
    assert fac.min() >= 0.7 - 1e-12 and fac.max() <= 1.3 + 1e-12
    allep = AO.apply_oscillation(ref, False, -1, 0.3, 24, 1.0)
    assert not np.array_equal(allep[:40], ref[:40])


@pytest.mark.slow
def test_aosc_amp0_is_bit_identical_to_sc1_and_stress_keeps_sc1_contract():
    import aosc_sc1 as AO
    SEEDS.check(14001, "integration", None, "aosc_sc1")
    sc1 = AO._sc1()
    nom = sc1.generate_seed_sc1(14001, n_trips=2, keep=True)
    a0 = AO.generate_seed_aosc(14001, amp=0.0, n_trips=2)
    assert a0.exogenous_hash == nom.exogenous_hash
    st = AO.generate_seed_aosc(14001, amp=0.3, period=24, n_trips=2)
    assert st.exogenous_hash != nom.exogenous_hash
    changed = 0
    for en, es in zip(nom.episodes, st.episodes):
        assert (en.persona, en.trip, en.slot, en.recipe) == (es.persona, es.trip, es.slot, es.recipe)
        assert en.comm == es.comm                       # requires/onset/interval unchanged
        assert np.array_equal(en.dx, es.dx) and np.array_equal(en.eps, es.eps)
        assert en.response_draw == es.response_draw
        if en.comm.requires_alert:
            on = en.comm.onset
            assert np.array_equal(en.p_obs[:on], es.p_obs[:on])
        changed += int(not np.array_equal(en.p_obs, es.p_obs))
    assert changed > 0.8 * len(nom.episodes)


def test_stress_analysis_is_descriptive_and_flags_coverage_loss():
    import analyze as AN
    base = dict(n_trips=20, n_required=40, n_req_abrupt=20, n_req_prog=20, n_alerts=50, n_stale12=1.0,
                tta_sum=40.0, tta_sum_abrupt=20.0, tta_sum_prog=20.0, n_executions=100.0)
    b0 = [_cl(f"P{i % 12}", 16001 + i // 12, n_detected=40, n_det_abrupt=20, n_det_prog=20, **base)
          for i in range(120)]
    same = [dict(c) for c in b0]
    worse = [_cl(f"P{i % 12}", 16001 + i // 12, n_detected=36, n_det_abrupt=18, n_det_prog=18, **base)
             for i in range(120)]
    r = AN.stress_descriptive({"B0": b0, "X": same, "Y": worse}, reps=500)
    assert "descriptive" in r["role"] and set(r["arms"]) == {"X", "Y"}
    assert r["arms"]["X"]["flag_coverage_loss_beyond_margin"] is False
    assert r["arms"]["Y"]["flag_coverage_loss_beyond_margin"] is True
    assert abs(r["arms"]["Y"]["coverage"]["delta"] + 0.10) < 1e-12
    assert not any(k in r["arms"]["Y"] for k in ("admissible", "success", "failed"))


def test_stress_final_requires_registered_role(monkeypatch, tmp_path):
    import run_final as RF
    mark = tmp_path / "mark.json"; mark.write_text(json.dumps({"code_hash": "h"}), encoding="utf-8")
    monkeypatch.setattr(RF.FZ, "verify", lambda: (True, []))
    monkeypatch.setattr(RF.FZ, "MARK", mark)
    monkeypatch.setattr(RF.PLAN, "code_hash", lambda: "h")
    monkeypatch.setattr(RF.FZ, "readiness", lambda: ({"items": {}}, []))
    with pytest.raises(SystemExit) as e:
        RF.preconditions("stress")
    assert "role not registered" in str(e.value)
    RF.preconditions("nominal")                       # nominal does not depend on the stress item


def test_random_control_matching_rule():
    import importlib.util                              # "select" clashes with the stdlib module
    spec = importlib.util.spec_from_file_location("ev2_select", SRC / "select.py")
    SEL = importlib.util.module_from_spec(spec); spec.loader.exec_module(SEL)
    rf = {"RF_0": (0.0025, 511.0), "RF_1": (0.005, 512.0), "RF_2": (0.01, 515.0), "RF_3": (0.02, 520.0)}
    rid, err = SEL.match_random(514.9, rf)
    assert rid == "RF_2" and abs(err - (515.0 - 514.9) / 514.9) < 1e-12
    rid, _ = SEL.match_random(513.5, rf)               # tie 512 vs 515 -> 1.5 each -> smaller prob
    assert rid == "RF_1"
