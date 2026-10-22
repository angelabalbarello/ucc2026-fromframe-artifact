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
