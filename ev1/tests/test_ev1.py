"""EV1 — equivalência dos executores com braços já verificados e travas de sementes.
(Escrito depois do congelamento; repete as verificações feitas antes do registro.)"""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "ev1" / "src"), str(ROOT / "artifact")]
import families as F  # noqa: E402
import grid  # noqa: E402

C1 = dict(theta_on=0.55, amax=3, gap=2, esc=0.1, endp=1, W=8, rho_max=0.6)
C2 = dict(theta_on=0.65, amax=4, gap=2, esc=0.1, endp=1, W=8, rho_max=0.6)


@pytest.fixture(scope="module")
def st():
    return F.stream(12001)


@pytest.fixture(scope="module")
def pilot():
    p = ROOT / "sc1/pilot/outputs/records_12001.json"
    rec = json.loads(p.read_text(encoding="utf-8"))["records"]
    return lambda a: [r["alerts"] for r in rec if r["arm"] == a]


@pytest.mark.parametrize("fam,cfg,allf,arm", [("S", C1, False, "A1"), ("S", C1, True, "REF"),
                                              ("S", C2, False, "A1-G2"), ("M", C2, False, "A2T"),
                                              ("M", C1, False, "A2T-G1")])
def test_executors_reproduce_pilot_arms(st, pilot, fam, cfg, allf, arm):
    assert [r["alerts"] for r in F.run(st, fam, cfg, allf)] == pilot(arm)


def test_fresh_family_without_frame_clock_is_e11_a1f(st, monkeypatch):
    import sc1
    from experiments.e11_camera_ready import posthoc as PH
    sd = sc1.generate_seed_sc1(12001)
    cand = dict(theta_on=0.55, theta_off=0.52, min_realert_gap=2, max_alerts_per_trip=3,
                escalation_delta=0.1, end_persistence=1)
    ref = [r["alerts"] for r in PH.run_a1x(sd, cand, F.MH, fresh=True)]
    monkeypatch.setattr(F, "tick", lambda g, s: None)
    assert [r["alerts"] for r in F.run(st, "F", C1)] == ref


def test_grids_equal_size_and_seeds_disjoint():
    assert {len(grid.configs(f)) for f in "SFM"} == {144}
    assert not set(grid.DEV_SEEDS) & set(grid.TEST_SEEDS)


def test_test_seeds_locked_without_flag():
    with pytest.raises(PermissionError):
        F.stream(13021 - 1) if not (F.CACHE / "sc1_13020.pkl").exists() else F.sc1.generate_seed_sc1(13020, n_trips=1)
