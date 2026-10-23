# Provenance: paper item → artifact file

Numbering follows the final camera-ready text (release v1.1.0 candidate). Paths are relative to the
repository root (`e10` = `artifact/experiments/e10_eaml`, `e11` =
`artifact/experiments/e11_camera_ready`, `k1` =
`artifact/experiments/k1_generator_correction`).

**Classes:**
- **frozen**: E10 result as run;
- **re-analysis**: post-acceptance analysis of frozen code or outputs;
- **definition**: text or equation corrected, number unchanged.

**Scenarios:** "original scenario" = generator `v7`; "borderline-peak
sensitivity analysis" (label "peak") = generator `v7_1`. See
`docs/GENERATOR_SPECIFICATION_NOTE.md`.

| Paper item | Source | Class |
|---|---|---|
| Table II (decision fields vs. audit fields), Algorithm 1, invariant E2 | `artifact/edge_runtime/{mheg,ossl,eaml,event_guard,runtime}.py`; `e10/arms.py` (`run_a2`); `e11/outputs/e2_check.json`, `refresh_followup.json`; `docs/ERRATA.md` | code |
| Table III (executed trace) | `e11/final_round/outputs/trace_a2_3001_P02_t1_s9.csv`, `trace_guard_state.txt` | re-analysis |
| Eq. (1) (TTA_ef as executed), delay over detected episodes | `e10/metrics.py` (`episode_outcomes`); `k1/outputs/summary_k1.json` (`delay_detected`); `e11/outputs/latency_alternatives.json` | definition |
| Eq. (2) and SAR values (uniform 12-frame window) | `e11/outputs/cost_by_arm.csv`, `summary_e11.json`, `sar_trace_counters.json` | re-analysis |
| Sec. IV-B (latent peak of L02 and other recipes) | `e11/final_round/outputs/latent_peaks_seed3001.json`; `k1/outputs/summary_k1.json` (`by_recipe`) | re-analysis |
| Sec. IV-B (trip slots, 480/2,400 per seed, attention recipes at base level) and Sec. VII (false alerts by recipe, thresholds); Supplementary Tables S0–S2 | `docs/SUPPLEMENTARY_TABLES.md`; `e11/final_round/dataset_tables.py` → `outputs/table_S1_recipes.{csv,md}`, `table_S1b_personas.md`; `e10/scenarios.py` (`TRIP_SLOTS`) | code + re-analysis |
| Sec. V-B (A3 separation rests on B) and Sec. VII (A2 admissible for B ≥ 2.481, A3 for B ≥ 2.54, no candidate A2–A5 in the peak analysis); Supplementary Table S2b | `e11/final_round/budget_range.py` → `outputs/budget_range.{json,md}` | re-analysis |
| Sec. VII (B inherited from an earlier specification, not recalibrated); Supplementary Table S2c | `docs/SUPPLEMENTARY_TABLES.md` S2c; `docs/PROTOCOLO_E10_EAML_confirmatorio.md` §5, §7, §10, §12, §13; `e10/run_dev.py` (`BUDGET`, `full_grid`); `e10/outputs*/spec_e10.json` (v1–v3); E9 origin: companion artifact v3.0.0, commit `7c59a90` (`Makefile`, `results_frozen/e9_tobe_result.json`, `results_frozen/run_manifest.json`) | documentation |
| Table IV (holdout, orig. and peak) | orig.: `e10/outputs/results_holdout.csv`, `summary_holdout.json` (SAR from E11); peak: `k1/outputs/summary_k1.json` (`holdout.means.v7_1`) | frozen + re-analysis |
| Table V (gates, orig., peak and A3) | `e10/outputs/summary_holdout.json`; `k1/outputs/summary_k1.json` (`e10_contrasts_uniformSAR`); `e11/final_round/outputs/gates_by_generator.txt` | frozen + re-analysis |
| Sec. V-B, V-C (A3, A-OSC in both scenarios) | `k1/outputs/summary_k1.json` (`holdout`, `aosc`) | re-analysis |
| Table VI (A4, A5, A1+F, max_skip, SAR thresholds, re-optimized EGS) | `e11/outputs/cost_by_arm.csv`, `raw_holdout.json`, `summary_e11.json`; `e10/outputs/strongaccept/strongaccept_result.json`; `e11/outputs/s3_uniform_sar.json`; `k1/outputs/summary_k1.json` (`s3`) | frozen + re-analysis |
| Table VII (guard clock, orig.) | `e11/outputs/egs_audit.json` | re-analysis |
| Table VII (guard clock, peak) | `e11/final_round/outputs/egs_audit_v7_1.json` (control: `egs_audit_v7.json` = `e11/outputs/egs_audit.json`) | re-analysis |
| Table VIII and Sec. V-F text (sensitivity, seeds 7001–7010: 20 variants listed; the 5 unlisted, ρmax 0.50, refresh age 2/6, τH 0.5/0.7, admissible; FAR lower in all 25; SAR lower in 24 and equal, zero in both arms, at τΔ×0.5) | `e11/outputs/sensitivity.csv` (columns `A1_sar`, `A2_sar`, `d_far`, `admissible`), `raw_sens.json`; peak sentence: `k1/outputs/summary_k1.json` (`sens`) | re-analysis |
| Sec. V-G cost (requests, served, net executions) | `k1/outputs/summary_k1.json` (`force_per_trip`, `exec_per_trip`); `e11/outputs/refresh_followup.json` | re-analysis |
| Table IX (microbenchmark) | `e10/outputs/bench_runtime_cost.json` | frozen (hardware-dependent) |
| Fig. 2 (A-OSC) | `e10/outputs/summary_aosc.json`; `figures/make_fig_aosc.py` | frozen |
| Sec. III-A (gate input variation = mean relative change over all 31 attributes) | `e10/scenarios.py` (`_dx_series`); `docs/ERRATA.md` (section "Manuscript text vs. executed code") | definition |
| Sec. VII, Internal validity (centered smoothing of latent risk, gaze and lane-offset; decisions causal; impact not quantified) | `artifact/pipeline_completo/synthetic_driver_risk_v7.py` (`generate_episode` step 6, `generate_eye_gaze_series`, `generate_lane_offset_series`); `docs/ERRATA.md` (section "Errata v1.0.1") | documentation |
| Sec. VI, "A separate re-selection study" (EV1; separate from this evaluation) | `supplementary/ev1_separate_study/` (report, protocol, results, hashes); code and records on branch `studies/ev1-sc1-reselection`, commit `d8079fd`, tag `ev1-study-d8079fd` | separate study |
| Persona ranges; 31-attribute inventory | `artifact/sim/driver_personas.py`; `e11/outputs/feature_inventory.csv` | code + re-analysis |
| Amendment trail | `e10/outputs_v1_strict/`, `outputs_v2_superiority/`, `outputs/spec_e10.json`; `docs/PROTOCOLO_E10_EAML_confirmatorio.md` | frozen |

Consolidated values: `docs/RESULTS_MATRIX.md`. Known docstring divergences:
`docs/ERRATA.md`.
