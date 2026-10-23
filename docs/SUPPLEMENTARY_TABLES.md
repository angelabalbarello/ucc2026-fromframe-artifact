# Supplementary Tables S1–S2: synthetic dataset and thresholds

Supplementary material for "From Frame to Episode" (UCC 2026). Everything here
is read from frozen code and existing outputs; nothing was re-run or re-tuned.
"Original scenario" is generator `v7`; "sensitivity" is the borderline-peak
sensitivity analysis (generator `v7_1`). See `GENERATOR_SPECIFICATION_NOTE.md`.

Regenerate S1 and S1b from `artifact/` with
`python -I experiments/e11_camera_ready/final_round/dataset_tables.py $PWD`.
S2 is a curated inventory; each row gives its code location.

## S0. Composition of the evaluation data

| Level | Content |
|---|---|
| Episode | T = 96 frames (≈10 s, Δt = 10/96 s); D = 31 attributes, 24 varying at sensor level 2 |
| Trip | 12 fixed slots in random order: 6 normal, 2 attention, 2 borderline, 1 abrupt-critical, 1 progressive-critical (`scenarios.TRIP_SLOTS`); the recipe is drawn uniformly within the slot's class |
| Cluster (persona × seed) | 20 trips = 240 episodes, of which 40 critical (20 abrupt, 20 progressive) |
| Seed | 12 personas × 20 trips × 12 = 2,880 episodes: 480 critical, 2,400 non-critical |
| Holdout | 20 seeds (3001–3020) = 240 clusters = 4,800 trips = 57,600 episodes: 9,600 critical, 48,000 non-critical |
| Development | 5 seeds (201–205), disjoint from the holdout |
| Fresh seeds | 6001–6010 (re-optimized safeguard), 7001–7010 (Table VIII sensitivity) |

Counting rules (`metrics.episode_outcomes`): recall and TTA_ef use critical
episodes with an onset; false alerts are all alerts in non-critical episodes
plus alerts before the onset of critical episodes (see `ERRATA.md`). Alert load
and FAR are per trip.

**Correction.** The protocol (§3) and the submitted paper describe the mix as
50/15/15/10/10 % with 576 critical and 2,304 non-critical episodes per seed. The
executed code uses the slot template above (50/16.7/16.7/8.3/8.3 %), i.e. 480
critical and 2,400 non-critical episodes per seed. The totals (2,880 per seed,
57,600 in the holdout) and all reported results are unaffected, because the
code computed them.

## S1. Recipes: declared definition, effective latent peak and false alerts

Latent peak = maximum over the episode of p_true = clip(y_clean · risk_mod),
seed 3001 (`final_round/outputs/latent_peaks_seed3001.json`). Episode and
false-alert counts cover all 20 holdout seeds
(`k1_generator_correction/outputs/summary_k1.json`, key `holdout/by_recipe`).
The two scenarios differ only in L02.

| Recipe | Class | Slots/trip (draw) | Curve | Declared target | Latent peak p50 (p10-p90), original | Latent peak p50, sensitivity | Holdout episodes | False alerts A0 / A1 / A2, original | False alerts A0 / A1 / A2, sensitivity |
|---|---|---|---|---|---|---|---|---|---|
| N01 | normal | 6 (1/3) | `flat_low` | 0.05 | 0.06 (0.04-0.07) | 0.06 | 9,683 | 0 / 0 / 0 | 0 / 0 / 0 |
| N02 | normal | 6 (1/3) | `flat_low` | 0.06 | 0.06 (0.06-0.06) | 0.06 | 9,642 | 0 / 0 / 0 | 0 / 0 / 0 |
| N03 | normal | 6 (1/3) | `flat_low` | 0.07 | 0.06 (0.06-0.06) | 0.06 | 9,475 | 0 / 0 / 0 | 0 / 0 / 0 |
| A01 | attention | 2 (1/3) | `flat_low` | 0.20 | 0.06 (0.06-0.06) | 0.06 | 3,215 | 0 / 0 / 0 | 0 / 0 / 0 |
| A02 | attention | 2 (1/3) | `flat_low` | 0.18 | 0.06 (0.06-0.06) | 0.06 | 3,212 | 0 / 0 / 0 | 0 / 0 / 0 |
| A03 | attention | 2 (1/3) | `flat_low` | 0.22 | 0.06 (0.06-0.06) | 0.06 | 3,173 | 0 / 0 / 0 | 0 / 0 / 0 |
| L01 | borderline (alert) | 2 (1/3) | `low_bump` | 0.38 | 0.50 (0.47-0.54) | 0.50 | 3,179 | 1,090 / 725 / 5 | 1,090 / 771 / 5 |
| L02 | borderline (alert) | 2 (1/3) | `peak_then_drop` | 0.35 | 0.85 (0.80-0.96) | 0.46 | 3,163 | 3,157 / 2,258 / 1,595 | 223 / 148 / 0 |
| L03 | borderline (alert) | 2 (1/3) | `low_bump` | 0.40 | 0.51 (0.49-0.57) | 0.51 | 3,258 | 1,754 / 1,211 / 7 | 1,754 / 1,291 / 8 |
| C01 | critical (abrupt) | 1 (1/4) | `peak_then_drop` | 0.95 | 1.00 (1.00-1.00) | 1.00 | 1,166 | 0 / 0 / 0 | 0 / 0 / 0 |
| C02 | critical (abrupt) | 1 (1/4) | `sine_then_spike` | 0.92 | 1.00 (0.80-1.00) | 1.00 | 1,235 | 0 / 0 / 0 | 0 / 0 / 0 |
| C03 | critical (abrupt) | 1 (1/4) | `sine_then_spike` | 0.97 | 1.00 (1.00-1.00) | 1.00 | 1,230 | 0 / 0 / 0 | 0 / 0 / 0 |
| C04 | critical (abrupt) | 1 (1/4) | `peak_then_drop` | 0.93 | 1.00 (1.00-1.00) | 1.00 | 1,169 | 0 / 0 / 0 | 0 / 0 / 0 |
| C05 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.92 | 1.00 (0.98-1.00) | 1.00 | 792 | 0 / 0 / 0 | 0 / 0 / 0 |
| C06 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.90 | 1.00 (0.91-1.00) | 1.00 | 794 | 0 / 0 / 0 | 0 / 0 / 0 |
| C07 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.94 | 1.00 (0.98-1.00) | 1.00 | 802 | 0 / 0 / 0 | 0 / 0 / 0 |
| C08 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.91 | 1.00 (0.96-1.00) | 1.00 | 804 | 0 / 0 / 0 | 0 / 0 / 0 |
| C09 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.91 | 1.00 (0.79-1.00) | 1.00 | 821 | 0 / 0 / 0 | 0 / 0 / 0 |
| C10 | critical (progressive) | 1 (1/6) | `critical_progressive` | 0.89 | 1.00 (0.97-1.00) | 1.00 | 787 | 0 / 0 / 0 | 0 / 0 / 0 |
| **Total** | | 12 | | | | | 57,600 | 6,001 / 4,194 / 1,607 | 3,067 / 2,210 / 13 |

Readings:

* **Attention recipes behave as normal ones.** Their sequences contain only
  `ESTADO_NORMAL`, so `find_event_segments` finds no event, the recipe curve is
  never applied, and the latent risk stays at `LOW_RISK_BASE` = 0.05 (≈0.06
  after persona exposure). The declared targets 0.18–0.22 are not used. The
  generator header ([F1]) describes older A01–A03 recipes (phone at standstill,
  grooming, conversation) with other targets; only the intended class ordering
  Normal < Attention < Borderline < Critical, motivated by Dingus et al. (2016),
  is documented.
* **All false alerts fall on the borderline recipes** in both scenarios, for
  every arm with per-recipe counts (A0–A5, A1+F, A1 with smaller max_skip).
  Normal, attention and pre-onset critical frames produce none, so FAR
  contrasts two borderline episodes per trip.
* **L01 and L03** peak near 0.50 (per-recipe 10th–90th percentiles 0.47–0.54
  and 0.49–0.57, seed 3001), close to A1's θ_on = 0.55 on the frame score and
  well below A2's θ_on = 0.65 on R_E. A1 emits 0.23 (L01) and 0.37 (L03) false
  alerts per episode in the original scenario (0.24 and 0.40 in the
  sensitivity scenario); A2 emits fewer than 0.003 in both.
* **L02** in the original scenario uses `peak_then_drop`, whose floor
  max(0.75, target + 0.05) overrides its 0.35 target, so its peak overlaps the
  critical band and sits on θ_peak = 0.85 (median 0.85). It causes 54 % of A1's
  and 99 % of A2's false alerts. In the sensitivity scenario its peak follows
  the target (median 0.46), and A2's false alerts drop from 1,607 to 13.
* **Critical recipes** reach latent peaks near 1.0 (10th percentile ≥ 0.78).
  Missed events are therefore caused downstream of the signal (suppression,
  alert capacity, re-alert gap, guard clock), not by an undetectable event.
* **Budget (post-hoc reading, not the original rationale).** With two
  critical episodes per trip, B = 2.5 alerts per trip allows one alert per
  critical episode plus about half an alert for borderline episodes and
  re-alerts. B was inherited from E9 (S2c); no derivation of the value is
  documented.
* **Recall granularity.** A cluster has 40 critical episodes (20 per onset
  regime), so one missed event moves its recall by 0.025 (0.05 within a
  regime). G2 is applied to the mean paired difference over 240 clusters, on
  which one event weighs about 1e-4.

### S1b. Personas (author-declared; `sim/driver_personas.py`, `scenarios.PERSONA_PROFILES`)

| Persona | Risk exposure (risk_mod) | Observability | Responsiveness | Fatigue |
|---|---|---|---|---|
| P01 | 0.80 | 0.90 | 0.85 | 0.15 |
| P02 | 1.28 | 0.85 | 0.60 | 0.30 |
| P03 | 1.18 | 0.75 | 0.65 | 0.55 |
| P04 | 1.12 | 0.85 | 0.70 | 0.35 |
| P05 | 1.10 | 0.80 | 0.75 | 0.30 |
| P06 | 1.22 | 0.85 | 0.70 | 0.30 |
| P07 | 1.16 | 0.85 | 0.60 | 0.35 |
| P08 | 1.20 | 0.70 | 0.55 | 0.60 |
| P09 | 1.20 | 0.85 | 0.60 | 0.40 |
| P10 | 1.32 | 0.65 | 0.45 | 0.50 |
| P11 | 1.10 | 0.70 | 0.75 | 0.35 |
| P12 | 1.15 | 0.75 | 0.70 | 0.50 |

### S1c. Declared observation and response models (`scenarios.py`)

| Model | Definition | Constants |
|---|---|---|
| Latent risk | p_true(t) = clip(y_clean(t) · risk_mod, 0, 1); y_clean is the recipe curve smoothed with a 3-frame kernel | `LOW_RISK_BASE` 0.05; curve floors in `curve_for_name` |
| Observation | p_obs(t) = clip(p_true(t) + ε_t · 0.10 · (1.2 − ω)), ε_t ~ N(0,1) pre-drawn | `OBS_NOISE_GAIN` 0.10; offset 1.2 |
| Detector output | p_obs(t) is what the "model" returns if it computes at t; confidence 0.95 | `arms.CONFIDENCE` |
| Entropy fed to the MHEG | binary entropy (bits) of the last output | `arms.h_bin` |
| Input variation Δx | mean of \|ΔX\| / (1 + \|X\|) over the 31 attributes; frame 0 forces computation | `scenarios._dx_series` |
| Driver response | q = clip(resp − 0.4 · fatigue · min(1, n_a/12), 0.05, 1), with a pre-sampled uniform draw | `scenarios.response_probability` |
| Context and event boosts | rain, traffic, night, seatbelt and siren boosts and `event_risk_boost` exist in the generator but affect only `y_frame_obs`, which E10 does not use; p_obs is built from y_clean | `generate_episode` |

## S2. Threshold inventory

Origin codes: **Grid** = selected on the 162-candidate development grid (seeds
201–205); **Calib** = computed from development data; **E9** = inherited from
the preceding study without re-tuning; **Decl** = declared by the authors
without a documented derivation; **Post-dev** = fixed after inspecting
development data; **Std** = statistical convention. "Table VIII" is the
one-factor-at-a-time sensitivity analysis on fresh seeds 7001–7010.

### Computation gate (MHEG)

| Threshold | Value | Location | Origin | Table VIII | Role and effect |
|---|---|---|---|---|---|
| τ_Δ (input variation) | 0.004973 | `run_dev.calibrate_tau_delta` → `spec_e10.json` | Calib (75th percentile of Δx, development, original scenario) | ×0.5 and ×2: both inadmissible | Sets how often the detector runs (×0.5: 368 → 981 runs/trip) and how stale reused evidence gets (×2: A1 SAR 0.46). The percentile itself is a convention. |
| τ_H (entropy) | 0.60 bits | `run_dev`, `policy_state.tau_h` | Decl | small effect | Forces computation whenever the last output lies in ≈[0.146, 0.854]. |
| max_skip | 8 frames (≈0.83 s) | `run_dev`, `policy_state.max_skip` | Decl / E9 | 4 and 12: small effect | Bounds consecutive reuse and therefore the confidence decay (0.95·0.97⁸ ≈ 0.74). |

### Suppression summary (OSSL)

| Threshold | Value | Location | Origin | Role and effect |
|---|---|---|---|---|
| Confidence when computed | 0.95 | `arms.CONFIDENCE` | Decl | Scale only. |
| Confidence decay per reused frame | 0.97 | `policy_state.confidence_decay_rate` | Decl | Feeds θ_conf (below). |
| Watch margin | 0.8 · τ_Δ | `policy_state.watch_margin` | Decl | Sets the "watch" label; no evaluated decision reads it. |
| Unsafe | Δx ≥ τ_Δ or elapsed > max_skip | `ossl` (`suppression_quality`) | Decl | Both conditions force computation in the MHEG, so a reused frame is not expected to be "unsafe" (code reading, not verified by execution). |
| max_skip_safe (refresh age) | 4 frames | `policy_state.max_skip_safe` | Decl | A refresh is requested when ρ > ρ_max and age > 4; refresh-age variant: small effect. |

### Episodic mediation (EAML)

| Threshold | Value | Location | Origin | Table VIII | Role and effect |
|---|---|---|---|---|---|
| W (window) | 8 frames | `spec_e10.json` (`a2_config`) | Grid {8, 12, 16} | W = 6 admissible; W = 10, 12 inadmissible | **Sensitive.** Longer windows lose recall and exceed the budget. |
| m (persistence) | 3 frames | idem | Grid {2, 3} | 2 and 4: admissible | Counts consecutive frames at level ≥ Alert (0.55). |
| θ_ep (episodic) | 0.70 | idem | Grid {0.65, 0.70, 0.75} | 0.65 and 0.75: admissible | Robust. |
| k (top-k) | 3 | `policy_state.top_k` | Decl | 2 and 4: admissible | Robust. |
| R_E weights | 0.7 · mean top-k + 0.3 · peak | `eaml.py` (`EAML.step`) | Decl | not tested | The score the guard compares with θ_on. |
| θ_peak | 0.85 | `policy_state.theta_peak` | Decl | not tested | One clause of RISK; L02's median peak (0.85) sits on it. |
| θ_slope | 0.04 | `policy_state.theta_slope` | Decl | not tested | One clause of RISK (escalation). |
| Level bins | 0.35 / 0.55 / 0.75 | `policy_state.level_bins` | Decl | not tested | Normal/Attention/Alert/Critical; used by the persistence clause and by the guard's redundant-alert flag (same class as the previous alert). Escalation depends only on the score (+0.10). |
| θ_conf (A2) | 0.30 | `arms.build_a2_policy` | Decl | not tested | Cannot block with max_skip = 8, because the mean window confidence is ≥ 0.74 (code reading). |
| ρ_max (reused fraction) | 0.60 | `policy_state.reused_ratio_max`, `arms.run_a2` | Decl ("strict majority") | 0.70: inadmissible | **Sensitive.** A logical rule, not a measured value. Also the stale-alert accounting threshold; the SAR ordering holds at 0.50, 0.60 and 0.70. |

### Event-governed safeguard (EGS)

| Arm | Values | Origin | Role and effect |
|---|---|---|---|
| A2 | θ_on 0.65, θ_off 0.62, gap 2 × 10, A_max 4, escalation 0.10, end persistence 1 × 10 | θ_on and A_max: Grid ({0.55, 0.60, 0.65} × {3, 4, 6}); θ_off = θ_on − 0.03, gap, escalation and end persistence: E9 | **θ_on is sensitive**: 0.60 exceeds the budget (2.53); 0.70 is admissible. Gap and end persistence count candidate frames (guard steps). |
| A1 | θ_on 0.55, θ_off 0.52, gap 2 × 10, A_max 3, escalation 0.10, end persistence 1 × 10 | E9 (C8), not re-tuned | Counts all frames. A1 exceeds the budget (2.90 alerts/trip); the re-optimized safeguard addresses a possible calibration advantage of A2. |
| A0 | θ 0.55, cooldown 24 frames, hysteresis 0.05 | Decl | Descriptive reference; not in the gates. |
| UNIT_FRAMES | 10 (`arms.UNIT_FRAMES`; 1 unit ≈ 1 s) | E9 | Source of the guard time-base difference between A1 and A2. |

### Protocol and metrics

| Threshold | Value | Location | Origin | Role and effect |
|---|---|---|---|---|
| B (alert budget, G3) | 2.5 alerts/trip | `run_dev.BUDGET`, `metrics`, `spec_e10.json` | E9 budgeted specification, inherited unchanged and not recalibrated for E10 (S2c) | **Decisive.** An engineering constraint, not a validated driver-tolerance threshold. A2 2.481 (admissible), A3 2.539 (fails only G3). Range of B per candidate: S2b. |
| TTA margin (G1) | 1.0 s | `run_dev.TTA_MARGIN_S` | Post-dev ("10 % of T_max") | Fixed after development data were seen; declared in the paper. Of the order of typical perception–brake times (≈0.7 s expected, ≈1.25 s unanticipated common, ≈1.5 s surprise; Green, 2000), a comparison made after the fact. |
| Recall margin (G2) | 0.02 | `run_dev.RECALL_MARGIN` | E9 | Applied to the mean paired Δrecall over 240 clusters (point estimate), overall and per onset regime. In the sensitivity scenario, A2's abrupt Δrecall of −0.025 fails it by 0.005 (about half an extra abrupt miss per cluster). |
| G4 / G5 | U90(ΔFAR) ≤ 0; 95 % CI excludes 0 | `metrics.gates_h2` | Std | — |
| z values | 1.645 (U90), 1.96 (CI95) | `metrics` | Std | — |
| T_max (miss penalty) | 10 s | `metrics.T_MAX_S` | Decl (episode length) | Added to the TTA_ef of a missed event. |
| SAR window | 12 frames | `arms.SAR_WINDOW` | Decl | A2's frozen SAR used its own W = 8 window; the uniform 12-frame window is the post-hoc reanalysis. |

### Simulator

| Threshold | Value | Location | Origin | Role and effect |
|---|---|---|---|---|
| Noise gain | 0.10 · (1.2 − ω) | `scenarios.OBS_NOISE_GAIN` | Decl | **Sensitive**: A2's recall advantage reverses with gain 0.05 or AR(1) noise and grows with 0.20. No literature anchor: the cited detectors report classification metrics (e.g., mAP 99.16 %, Sajid et al., 2021), which do not map onto a frame-level probability-noise model. |
| Fatigue drag | 0.4 · fatigue · min(1, n/12); clip 0.05–1 | `scenarios.response_probability` | Decl | Responsiveness and fatigue were not varied. |
| Base risk | 0.05 | `LOW_RISK_BASE` (generator) | Decl | Latent level of all normal and attention episodes. |
| Curve floors | flat_low max(0.05, 0.8·target); low_bump max(0.35, target+0.05); peak_then_drop max(0.75, target+0.05); sine_then_spike max(0.7, target); progressive peak U(max(0.78, target−0.08), min(1, max(0.95, target))) | `curve_for_name` (generator) | Decl | The 0.75 floor moves L02 into the critical band. |
| Target mapping | clip(0.05 + (OR − 1)/12.5) | generator header [F1] | Decl mapping on SHRP2 odds ratios | Documented only for the older attention recipes; current targets are declared. |
| A-OSC recipes | L04-osc 0.50 ± 0.12 (period 12); C11-flutter 0.45 ± 0.12 (period 8), onset 48, ramp to 0.90 | `scenarios._osc_recipe` | Decl | Deliberately constructed stress regime. |

### S2b. Range of B over which each candidate is admissible

B enters only G3; the other gates do not depend on it. Applying the frozen
`metrics.gates_h2` to the existing holdout outputs (`raw_k1_holdout.json`,
uniform-window SAR) gives the range below. Produced by
`final_round/budget_range.py`; nothing is re-run.

| Scenario | Arm | Alerts/trip | Gates failing for any B | Admissible for |
|---|---|---|---|---|
| original | A2 | 2.481 | — | B >= 2.481 |
| original | A3 | 2.539 | — | B >= 2.539 |
| original | A4 | 2.478 | — | B >= 2.478 |
| original | A5 | 2.481 | — | B >= 2.481 |
| borderline-peak sensitivity | A2 | 2.347 | G2_recall_abrupt | no B |
| borderline-peak sensitivity | A3 | 2.440 | G1n_tta_abrupt, G2_recall, G2_recall_abrupt, G2_recall_progressive | no B |
| borderline-peak sensitivity | A4 | 2.343 | G2_recall_abrupt | no B |
| borderline-peak sensitivity | A5 | 2.347 | G2_recall_abrupt | no B |

In the original scenario, A2 (and A4, A5) and the ablation A3 differ in
admissibility only through B, within 2.481 ≤ B < 2.539 (A4 already passes at
B ≥ 2.478). In the borderline-peak sensitivity analysis, no candidate (A2–A5)
is admissible for any B.

### S2c. Provenance of B

**Origin (E9).** The value comes from the E9 experiment of the companion
artifact *SafeDrive TO-BE: Event-Aware Verification for Edge-Cloud Control
Loops*, version 3.0.0 (author's local repository, commit
`7c59a90e4a178c13ca2bc997a36b6c64c615943e`, 2026-08-31; not public at the
time of writing, so it is not cited in the paper). E9 had two specifications:

| E9 specification | Alert constraint | Source in the E9 artifact (commit `7c59a90`) |
|---|---|---|
| strict v1 | no increase in alerts versus the fixed incumbent policy (`nonincrease_vs_fixed`, margin 0) | `src/experiments/run_e9_tobe.py` (`alert_constraint`, default when no limit is given) |
| budgeted v2 | absolute limit of 2.5 alerts/trip | `Makefile` (target running `src.experiments.run_e9_tobe … --max-alerts-per-trip 2.5`; SHA-256 `53e2fd85…`); recorded in `results_frozen/e9_tobe_result.json` (`alert_constraint = {type: absolute, max_alerts_per_trip: 2.5}`; SHA-256 `d6579256…`, listed in `results_frozen/MANIFEST.sha256`) and `results_frozen/run_manifest.json` (`tobe_evaluation.alert_budget_per_trip = 2.5`; SHA-256 `e85fa808…`) |

In E9 the strict v1 specification produced an empty admissible set; under the
budgeted v2 specification, configuration C8 (A1 in this study) was promoted
with 2.187 alerts/trip against 1.708 for the fixed policy. The E9 artifact
records no derivation of the value 2.5; its manuscript describes the alert
budget as "an engineering decision, not a direct measure of driver fatigue".

**Inheritance in E10 (this study).**

| Evidence | Location (this repository) |
|---|---|
| Metric 4: "orçamento B = 2,5 — mesmo valor de E9" | `docs/PROTOCOLO_E10_EAML_confirmatorio.md` §5; gate G3 ≤ 2,5 in §7 |
| Limitation 3: "Orçamento B=2,5 e margens (0,02) herdados de E9 por consistência — são escolhas de engenharia, não constantes validadas com humanos" | same file, §10 |
| Amendment v2: "G3 inalterado: orçamento absoluto B = 2,5"; amendment v3 keeps "G3 Alertas/viagem ≤ 2,5" | same file, §12 (v2) and §13 (v3) |
| Constant, not a grid parameter: `BUDGET = 2.5`; `full_grid()` varies W, m, θ_ep, θ_on and A_max only | `artifact/experiments/e10_eaml/run_dev.py` |
| Same value in all three frozen specifications (`budget_alerts_per_trip = 2.5`) | `outputs_v1_strict/spec_e10.json` (v1), `outputs_v2_superiority/spec_e10.json` (v2), `outputs/spec_e10.json` (v3, SHA-256 `671b7619…`, in the freeze manifest) |

**Not recalibrated.** No E10 document or script derives B from E10 data, and
the value is identical in every specification. The scenario load differs
between the studies: the same C8 configuration gives 2.187 alerts/trip in E9
and 2.898 in E10 (A1), so B = 2.5 sits at a different point of each scenario.

**What B is and is not.** An engineering constraint inherited from E9, not a
validated driver-tolerance threshold. The relations in S1 (one alert per
critical episode plus half an alert) are post-hoc readings, not the original
rationale. Sensitivity of the verdicts to B is in S2b.

### Summary

Admissibility depends on B, the 1.0 s TTA margin, θ_on, W, ρ_max, τ_Δ and the
noise model, and, through the L02 floor, on the generator. Most of these are
declared or inherited. A2's FAR and stale-alert reductions hold in every
Table VIII variant and in both scenarios; the admissible verdict does not.
