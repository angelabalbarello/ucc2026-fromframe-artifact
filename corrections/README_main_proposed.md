# Artifact — From Frame to Episode: Evidence-Preserving Alert Mediation for Selective Inference in Vehicular Edge Systems

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24956529.svg)](https://doi.org/10.5281/zenodo.24956529)

> **Version matching the published paper:** the artifact that corresponds to the final
> UCC 2026 paper (camera-ready, paper 3998) is tag
> [`v1.1.0`](https://github.com/angelabalbarello/ucc2026-fromframe-artifact/tree/v1.1.0)
> (commit `88f577e`, branch `release/v1.1.0-candidate`). It contains every result cited
> in the final text, including the executed trace (Table III), the guard-clock rows of the
> borderline-peak analysis (Table VII), the range of the alert budget B and the errata.
> The separate re-selection study EV1 is on branch
> [`studies/ev1-sc1-reselection`](https://github.com/angelabalbarello/ucc2026-fromframe-artifact/tree/studies/ev1-sc1-reselection)
> (commit `d8079fd`).
>
> **Correction in preparation (not released):** a candidate after v1.1.0 fixes the age used
> by the EAML forced-refresh rule, which was bounded by the window length. The fix does not
> change any result of the paper (W = 8; re-executed with 0 changed episodes). It changes the
> EV1 mediation configurations with W = 4, where the refresh was unreachable. Until it is
> released, v1.1.0 remains the version of record.
>
> **EV2 (in preparation):** a follow-up study on the provenance of the evidence behind each
> alert is being prepared from the EV1 code. It has not been run on its final seeds.
>
> This `main` branch keeps the version attached to the submission, unchanged. Branch
> `release/v1.0.0` (commit `6c753ec`) is the earlier camera-ready release.

Frozen artifact for the paper (UCC 2026 submission). All data is synthetic;
episodes are generated deterministically by the included generator and
personas, and every reported number comes from the frozen outputs in
`artifact/experiments/e10_eaml/outputs*`.

## Layout

```
artifact/                the reviewer artifact (unchanged from the version
                         attached to the submission; integrity covered by
                         artifact/MANIFEST.sha256)
  edge_runtime/          MHEG scheduler, OSSL suppression layer, EAML mediation,
                         event guard, runtime
  experiments/e10_eaml/  protocol code (scenarios, arms A0-A4, metrics, runners)
                         + frozen outputs: spec_e10.json, results/summary for the
                         20-seed holdout, A-OSC stress, development grid,
                         strong-accept post-hoc analyses, runtime microbenchmark,
                         and the two earlier specifications that produced empty
                         admissible sets (outputs_v1_strict, outputs_v2_superiority)
  pipeline_completo/     synthetic risk generator (behavioral recipes)
  sim/                   the twelve driver personas
paper/                   submitted manuscript source, figure and PDF
docs/                    the confirmatory protocol with its v1/v2/v3 amendment
                         trail (in Portuguese; the amendment history is also
                         machine-readable in spec_e10.json)
```

## Reproducing

From `artifact/`, with Python 3.12 and numpy:

```
python -m experiments.e10_eaml.run_dev
python -m experiments.e10_eaml.run_holdout
python -m experiments.e10_eaml.run_aosc
python -m experiments.e10_eaml.run_strongaccept
python -m experiments.e10_eaml.bench_runtime_cost
```

## Table map (paper → frozen output)

| Paper item | Source file (under artifact/experiments/e10_eaml/) |
|---|---|
| Table III (frozen holdout) | outputs/summary_holdout.json, outputs/results_holdout.csv |
| Table IV (stratified by onset) | outputs/summary_holdout.json (abrupt/progressive fields) |
| Table V (admissibility gates) | outputs/summary_holdout.json (gate booleans, U90) |
| Table VI (post-hoc mechanism/baseline checks) | outputs/strongaccept/strongaccept_result.json |
| Table VII (runtime microbenchmark) | outputs/bench_runtime_cost.json |
| Fig. 2 (A-OSC stress) | outputs/summary_aosc.json, outputs/results_aosc.csv |
| Empty admissible sets (Sec. IV) | outputs_v1_strict/, outputs_v2_superiority/ |

## Notes

- The frozen configuration and seed lists live in
  `artifact/experiments/e10_eaml/outputs/spec_e10.json` (development seeds
  201–205, holdout seeds, amendment notes, per-seed exogenous hashes for the
  common-random-numbers integrity check).
- The tables were transcribed from the JSON summaries; there is no LaTeX
  table generator in the artifact.
- `artifact/MANIFEST.sha256` covers the 37 files of the reviewer artifact
  exactly as submitted; the `paper/` and `docs/` folders were added afterwards
  and are not part of that manifest.
