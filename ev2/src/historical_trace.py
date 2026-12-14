"""Regression fixture: the historical A2/W8 trace of the paper (Table III), E10 generator v7,
holdout seed 3001 (reanalysis), persona P02, trip 1, slot 9. Re-executes the trip exactly as
experiments.e10_eaml.arms.run_a2 does (historical runtime, trip-persistent guard) and returns
the EV2 audit of the alert at t=92. This fixture is A2/W8; M108/W4 is NOT required to
reproduce the same event.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arms as A  # noqa: E402  (also puts the historical artifact on sys.path)
import seeds as SEEDS  # noqa: E402
from edge_runtime import EdgeRuntime, EventAwareGovernance  # noqa: E402
from experiments.e10_eaml import arms as E10, scenarios  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def a2_trace_audit(seed=3001, persona="P02", trip=1, slot=9, t_alert=92):
    SEEDS.check(seed, "reanalysis")
    spec = json.loads((ROOT / "artifact/experiments/e10_eaml/outputs/spec_e10.json").read_text(encoding="utf-8"))
    sd = scenarios.generate_seed(seed, spec["personas"], spec["n_trips"])
    pol = E10.build_a2_policy(spec["a2_config"], spec["mheg_config"])
    for p, tr, episodes in sd.trips():
        if (p, tr) != (persona, trip):
            continue
        g = EventAwareGovernance(theta_off=pol.theta_off, min_realert_gap=pol.min_realert_gap,
                                 max_alerts_per_trip=pol.max_alerts_per_trip,
                                 escalation_delta=pol.escalation_delta, end_persistence=pol.end_persistence)
        trip_alerts = 0
        for ep in episodes:
            def infer(t, _ep=ep):
                q = float(_ep.p_obs[t]); return q, E10.h_bin(q), E10.CONFIDENCE
            rt = EdgeRuntime(pol, infer); rt.eaml.guard = g
            win = []
            for t in range(E10.WINDOW_T):
                dec = rt.process_frame(delta_x=float(ep.dx[t]))
                win = (win + [0 if rt.mheg._suppression_count == 0 else 1])[-E10.SAR_WINDOW:]
                if dec.action == "alert":
                    if ep.slot == slot and t == t_alert:
                        items = rt.eaml.buffer.items
                        return dict(decision=dec, audit=A.audit_alert(t, items, [A._p_of(e) for e in items],
                                                                      sum(win) / len(win), dec.reused_ratio),
                                    recipe=ep.recipe, onset=ep.onset)
                    rt.observe_response(E10._respond(ep, trip_alerts)); trip_alerts += 1
    raise LookupError("trace alert not found")
