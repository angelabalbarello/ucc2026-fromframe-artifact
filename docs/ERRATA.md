# Errata: docstrings and comments of frozen files

The files below are covered by the frozen manifests and are left unchanged.
Read their docstrings against the executed behavior described here.

| File | Docstring or comment says | Executed behavior | Evidence |
|---|---|---|---|
| `artifact/edge_runtime/eaml.py` (module docstring) | "a single isolated Critical frame does not, by itself, satisfy RISK" | The `peak >= theta_peak` (0.85) clause alone satisfies RISK, and the persistence run counts reused copies of a value. RISK is necessary but not sufficient; delivery also needs the freshness check and the guard. | `EAML.step` (RISK section), `EpisodicBuffer.persistence`; `e11_camera_ready/outputs/e2_check.json` |
| `artifact/experiments/e10_eaml/arms.py` (module docstring) | "SAR is measured externally for all arms with the same window" | True for A0, A1 and A3 (12-frame external window). `run_a2` uses `dec.reused_ratio`, the EAML's own W=8 window, on which A2's SAR is zero by rule. The uniform 12-frame window for all arms is the post-hoc reanalysis in `e11_camera_ready/posthoc.py`. | `run_a2` (`if dec.reused_ratio > 0.60`) |
| `artifact/edge_runtime/policy_state.py` (`min_realert_gap` comment) | "minimum frames between alerts" | In E10 the spec value (2) is multiplied by `UNIT_FRAMES`=10: A1 counts 20 frames; A2 counts 20 candidate frames (guard steps). `end_persistence` (1) also becomes 10. | `arms.run_a1`, `arms.build_a2_policy` |
| `artifact/edge_runtime/ossl.py` (`elapsed_since_compute`) | presented as the age input | The EAML never reads this field. Age is derived from the position of the newest `ZState` in the window (`EpisodicBuffer.last_compute_age`). | `eaml.py` |
| `artifact/experiments/e11_camera_ready/README.md` (A5 row) | "OSS reduced to provenance + age (no decay, quality=safe)" | A5 keeps provenance, carried p and the unread `reused_from`/`elapsed` fields; fixes decay at 0.95 and quality at `safe`; zeroes variation, entropy, proxy and margins. | `posthoc.run_a2x(minimal_oss=True)` |
| `artifact/experiments/e10_eaml/metrics.py` vs. protocol §5 | protocol: FAR = alerts in N/A/L episodes | The code also counts alerts before the onset of critical episodes. | `episode_outcomes` |
| `docs/PROTOCOLO_E10_EAML_confirmatorio.md` §3 (and the submitted paper) | recipe mix "50% N, 15% A, 15% L, 10% C-abrupt, 10% C-progressive"; 576 critical and 2,304 non-critical episodes per seed | `scenarios.TRIP_SLOTS` = 6 N, 2 A, 2 L, 1 abrupt, 1 progressive per trip (50/16.7/16.7/8.3/8.3%): 480 critical and 2,400 non-critical episodes per seed. Totals (2,880 per seed, 57,600 holdout) and all results come from the code and are unaffected. | `scenarios.TRIP_SLOTS`; `docs/SUPPLEMENTARY_TABLES.md` S0 |
| `pipeline_completo/synthetic_driver_risk_v7.py` (header [F1], also [G1]) | A01–A03 risk targets obtained from SHRP2 odds ratios ("phone at standstill", "grooming", "conversation"; [G1] cites "A01 phone at 0 km/h") | The A01–A03 recipes in the file are rain, congested night traffic and rainy night highway, with declared targets 0.20/0.18/0.22. Their sequences contain only `ESTADO_NORMAL`, so no event segment exists, the curve is never applied and their latent risk stays at `LOW_RISK_BASE` (≈0.06 after persona exposure), as in normal recipes. | `generate_episode` (`find_event_segments`); `final_round/outputs/latent_peaks_seed3001.json`; S1 |

## Errata v1.0.1 (local draft, not published): simulator properties identified after v1.0.0

Release v1.0.0 is unchanged. The frozen code, configurations and results are not
modified. This entry documents a property of the synthetic generator; its effect on
the reported metrics has not been quantified.

| File | Property | Consequence | Evidence |
|---|---|---|---|
| `pipeline_completo/synthetic_driver_risk_v7.py` (`generate_episode`, step 6) | The latent risk `y_frame_clean`, from which `p_obs` is built, is smoothed with a centered 3-frame window (`np.convolve(..., mode='same')`). | A centered 3-frame mean equals a causal (trailing) 3-frame mean advanced by one frame (0.10 s). The simulated signal therefore anticipates the behavioral onset by one frame. | Interior frames: `centered(t) = trailing(t+1)` up to float32 rounding (max abs. difference ≈1e-7 on sampled episodes). |
| same file (`generate_eye_gaze_series`, `generate_lane_offset_series`) | The gaze feature (channel 29) and the lane-offset feature (channel 30) are smoothed with centered 5-frame and 3-frame windows. | These channels enter the change measure `dx` that drives the MHEG scheduler; their smoothed values anticipate later frames by up to two (gaze) and one (lane) frame. | `scenarios._dx_series` uses all channels of `X`. |

All arms receive the same inputs. The impact of these anticipated components on
recall, latency, alert load and the admissibility verdicts has not been quantified, and
the frozen evaluation has not been re-run.

### Manuscript text vs. executed code

| Location | Text says | Executed behavior | Evidence |
|---|---|---|---|
| Manuscript (submitted and camera-ready up to 2026-10-23), Level 1 description | "input variation over a kinematic subset" | `scenarios._dx_series` computes `dx` as the mean over **all 31 attributes** of `abs(x_t − x_{t−1}) / (1 + abs(x_{t−1}))`; frame 0 is forced to compute. The final manuscript states this. | `experiments/e10_eaml/scenarios.py` |
