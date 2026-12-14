"""Refresh-age correction (candidate after v1.1.0; corrections/CHANGELOG.md).

The forced-refresh predicate of the EAML is `reused > rho_max and age > max_skip_safe`.
In v1.1.0 `age` was EpisodicBuffer.last_compute_age(), bounded by the window length
(<= W). These tests pin down:
  * the historical mode ("window_truncated") reproduces v1.1.0 exactly;
  * the corrected mode ("since_last_compute") uses the real age since the last
    computation of the episode;
  * the two modes are identical whenever W > max_skip_safe (A2: W=8, max_skip_safe=4),
    and differ only when W <= max_skip_safe (EV1 family M with W=4);
  * boundaries: age == max_skip_safe never triggers, age == max_skip_safe+1 triggers.
"""
import dataclasses
import random

import pytest

from edge_runtime import EAML, EdgePolicy, MHEGScheduler, OSSLayer
from edge_runtime.eaml import REFRESH_AGE_MODES

BASE = dataclasses.replace(EdgePolicy(), tau_delta=0.005, theta_conf=0.30, theta_on=0.65,
                           theta_off=0.62, min_realert_gap=20, max_alerts_per_trip=4,
                           end_persistence=10)


def pol(w, mode, **kw):
    return dataclasses.replace(BASE, window_w=w, refresh_age_mode=mode, **kw)


class _Mheg:
    """Records force requests; never computes by itself."""
    def __init__(self):
        self.requests = 0

    def request_force_compute(self):
        self.requests += 1


def drive(policy, compute_flags, p=0.9):
    """Feed EAML one episode: compute_flags[t] True -> z_t with p, else OSS_t.
    Returns the list of decisions and the number of force requests."""
    from edge_runtime.mheg import MHEGDecision
    m = _Mheg()
    ossl, eaml = OSSLayer(policy), EAML(policy, mheg=m)
    out = []
    for t, c in enumerate(compute_flags):
        d = MHEGDecision(bool(c), "test", 0.0, 0.0, 0)
        ev = ossl.materialize(t, d, p_t=p, entropy_t=0.5, confidence_t=0.95) if c else ossl.materialize(t, d)
        out.append(eaml.step(ev))
    return out, m.requests


def test_default_mode_is_corrected_and_modes_are_validated():
    assert EdgePolicy().refresh_age_mode == "since_last_compute"
    assert set(REFRESH_AGE_MODES) == {"since_last_compute", "window_truncated"}
    with pytest.raises(ValueError):
        EAML(dataclasses.replace(BASE, refresh_age_mode="bogus"))


@pytest.mark.parametrize("w", [3, 4])
def test_window_truncated_never_refreshes_when_w_le_max_skip_safe(w):
    flags = [True] + [False] * 30                      # one computation, then reuse only
    decs, req = drive(pol(w, "window_truncated"), flags)
    assert req == 0
    assert all(d.action != "force_compute_before_alert" for d in decs)
    assert max(d.refresh_age for d in decs) == w       # truncated at W


@pytest.mark.parametrize("w", [3, 4])
def test_since_last_compute_refreshes_with_w_le_max_skip_safe(w):
    flags = [True] + [False] * 30
    decs, req = drive(pol(w, "since_last_compute"), flags)
    first = next(d for d in decs if d.action == "force_compute_before_alert")
    assert first.refresh_age == BASE.max_skip_safe + 1 == first.t   # first frame with age 5
    assert req >= 1
    assert all(d.last_compute_age <= w for d in decs)  # window age still reported as before


def test_boundary_age_equal_to_max_skip_safe_does_not_trigger():
    # W=8, reuse share must exceed 0.60 -> after 5 reused frames of 8 (0.625) with age 5.
    flags = [True] * 3 + [False] * 4                  # t=6: age 4, reuse 4/7=0.571
    decs, _ = drive(pol(8, "since_last_compute"), flags)
    assert decs[-1].refresh_age == 4 and decs[-1].action != "force_compute_before_alert"
    flags = [True] * 3 + [False] * 5                  # t=7: age 5, reuse 5/8=0.625
    decs, _ = drive(pol(8, "since_last_compute"), flags)
    assert decs[-1].refresh_age == 5 and decs[-1].action == "force_compute_before_alert"


def test_reuse_share_exactly_060_does_not_trigger():
    # W=5: 3 reused of 5 = 0.60 exactly (rule is strict '>') with real age 3 -> no.
    flags = [True, True, False, False, False]
    decs, _ = drive(pol(5, "since_last_compute", max_skip_safe=2), flags)
    assert abs(decs[-1].reused_ratio - 0.60) < 1e-12
    assert decs[-1].action != "force_compute_before_alert"


def test_age_resets_after_a_served_computation():
    flags = [True] + [False] * 6 + [True] + [False] * 2
    decs, _ = drive(pol(4, "since_last_compute"), flags)
    assert decs[7].refresh_age == 0 and decs[9].refresh_age == 2


@pytest.mark.parametrize("w", [5, 6, 8, 10, 12])
def test_modes_identical_when_w_gt_max_skip_safe(w):
    rng = random.Random(1000 + w)
    for _ in range(200):
        n = rng.randint(1, 40)
        flags = [True] + [rng.random() < 0.3 for _ in range(n - 1)]
        ps = [rng.random() for _ in range(n)]
        a = _decisions_with_ps(pol(w, "window_truncated"), flags, ps)
        b = _decisions_with_ps(pol(w, "since_last_compute"), flags, ps)
        assert [(d.action, d.episode_risk) for d in a] == [(d.action, d.episode_risk) for d in b]


def test_modes_differ_somewhere_when_w_le_max_skip_safe():
    rng = random.Random(7)
    differ = 0
    for _ in range(200):
        flags = [True] + [rng.random() < 0.15 for _ in range(39)]
        ps = [0.95] * 40
        a = _decisions_with_ps(pol(4, "window_truncated"), flags, ps)
        b = _decisions_with_ps(pol(4, "since_last_compute"), flags, ps)
        differ += [d.action for d in a] != [d.action for d in b]
    assert differ > 0


def _decisions_with_ps(policy, flags, ps):
    from edge_runtime.mheg import MHEGDecision
    m = _Mheg()
    ossl, eaml = OSSLayer(policy), EAML(policy, mheg=m)
    out = []
    for t, (c, p) in enumerate(zip(flags, ps)):
        d = MHEGDecision(bool(c), "test", 0.0, 0.0, 0)
        ev = ossl.materialize(t, d, p_t=p, entropy_t=0.5, confidence_t=0.95) if c else ossl.materialize(t, d)
        out.append(eaml.step(ev))
    return out


def test_runtime_with_real_mheg_serves_request_next_frame():
    """With W=4 and the corrected age, a force request is served by the MHEG at t+1."""
    p = pol(4, "since_last_compute", max_skip=8)
    m = MHEGScheduler(p)
    ossl, eaml = OSSLayer(p), EAML(p, mheg=m)
    served = []
    for t in range(30):
        d = m.decide(0.0, 0.0 if t else 1.0)          # frame 0 computes (entropy), then skips
        served.append(d.trigger_reason)
        ev = ossl.materialize(t, d, p_t=0.95, entropy_t=0.2, confidence_t=0.95) if d.compute else ossl.materialize(t, d)
        dec = eaml.step(ev)
        if dec.action == "force_compute_before_alert":
            nxt = m.decide(0.0, 0.0)
            assert nxt.compute and nxt.trigger_reason == "force_compute"
            return
    pytest.fail("no forced refresh with corrected age and W=4")
