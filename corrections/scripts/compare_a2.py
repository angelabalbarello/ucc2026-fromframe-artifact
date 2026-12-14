"""Before/after reanalysis of the refresh-age correction for A2 (E10 frozen config, W=8).

Scenarios: "original" (generator v7, the paper's main holdout) and "peak" (generator v7.1,
borderline-peak sensitivity, K1). Seeds: the historical public holdout 3001-3020
(reanalysis of known data, not a new test). Both sides run with THIS candidate's runtime;
only EdgePolicy.refresh_age_mode changes. The "before" side is checked against the frozen
historical outputs (results_holdout.csv for "original"; K1 raw_k1_holdout.json for "peak").

Usage (from the candidate root):  python -I corrections/scripts/compare_a2.py original|peak [seeds...]
"""
from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common  # noqa: E402

ART = common.CANDIDATE / "artifact"
sys.path.insert(0, str(ART))
from experiments.e10_eaml import arms, metrics, scenarios  # noqa: E402

FIELDS = ("recall", "recall_abrupt", "recall_progressive", "tta_ef", "far_per_trip",
          "alerts_per_trip", "sar", "redundant_per_trip", "force_per_trip")


def run_mode(sd, spec, mode):
    orig = arms.build_a2_policy
    arms.build_a2_policy = lambda a2, mh: common.with_mode(orig(a2, mh), mode)
    try:
        return arms.run_a2(sd, spec["a2_config"], spec["mheg_config"])
    finally:
        arms.build_a2_policy = orig


def frozen_clusters(scenario):
    out = {}
    if scenario == "original":
        p = ART / "experiments/e10_eaml/outputs/results_holdout.csv"
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if r["arm"] == "A2":
                out[(r["persona"], int(r["seed"]))] = {k: float(r[k]) for k in FIELDS if k in r}
    else:
        d = json.loads((ART / "experiments/k1_generator_correction/outputs/raw_k1_holdout.json").read_text())
        for run in d["runs"]:
            for c in run["v7_1"]["arms"]["A2_frozen"]["clusters"]:
                out[(c["persona"], int(c["seed"]))] = {k: float(c[k]) for k in FIELDS if k in c}
    return out


def main():
    scenario = sys.argv[1]
    assert scenario in ("original", "peak")
    spec = json.loads((ART / "experiments/e10_eaml/outputs/spec_e10.json").read_text(encoding="utf-8"))
    seeds = [int(s) for s in sys.argv[2:]] or spec["holdout_seeds"]
    if scenario == "peak":
        from experiments.k1_generator_correction import genswitch
        genswitch.use("v7_1")
    od = common.out_dir(f"a2_{scenario}")
    env = common.env_record(dict(scenario=scenario, seeds=seeds, arm="A2", config="spec_e10.json a2_config",
                                 window_w=spec["a2_config"]["window_w"], comparison="refresh_age_mode"))
    frozen = frozen_clusters(scenario)
    cl = {m: [] for m in common.MODES}
    ep_diff = []; frozen_mismatch = []; t0 = time.time()
    for seed in seeds:
        sd = scenarios.generate_seed(seed, spec["personas"], spec["n_trips"])
        recs = {m: run_mode(sd, spec, m) for m in common.MODES}
        for a, b in zip(recs["window_truncated"], recs["since_last_compute"]):
            if (a["alerts"], a["computed"], a.get("force", a.get("force_compute"))) != \
               (b["alerts"], b["computed"], b.get("force", b.get("force_compute"))):
                ep_diff.append(dict(seed=seed, persona=a.get("persona"), slot=a.get("slot"),
                                    before=a["alerts"], after=b["alerts"]))
        for m in common.MODES:
            cs = metrics.collect_clusters(recs[m], seed, spec["personas"], spec["n_trips"])
            cl[m].extend(cs)
        for c in metrics.collect_clusters(recs["window_truncated"], seed, spec["personas"], spec["n_trips"]):
            f = frozen.get((c["persona"], seed))
            if f is None:
                frozen_mismatch.append(dict(seed=seed, persona=c["persona"], reason="no frozen row"))
                continue
            bad = {k: (c[k], f[k]) for k in f if abs(float(c[k]) - f[k]) > 1e-9}
            if bad:
                frozen_mismatch.append(dict(seed=seed, persona=c["persona"], diffs=bad))
        print(f"{time.strftime('%H:%M:%S')} {scenario} seed {seed} ep_diff={len(ep_diff)} "
              f"frozen_mismatch={len(frozen_mismatch)} {time.time() - t0:.0f}s", flush=True)
    summ = {m: metrics.summary_row(f"A2[{m}]", cl[m]) for m in common.MODES}
    common.write_json(od / "result.json", dict(env=env, episodes_changed=len(ep_diff), episode_diffs=ep_diff[:200],
                                               before_vs_frozen_mismatches=frozen_mismatch,
                                               summary=summ, elapsed_s=round(time.time() - t0, 1)))
    with open(od / "clusters.csv", "w", newline="", encoding="utf-8") as f:
        rows = [dict(mode=m, **c) for m in common.MODES for c in cl[m]]
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("DONE", od, "episodes_changed", len(ep_diff), "frozen_mismatch", len(frozen_mismatch))


if __name__ == "__main__":
    main()
