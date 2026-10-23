# EV1 companion report — re-selection study on a revised simulator contract (SC1)

Companion documentation to "From Frame to Episode: Evidence-Preserving Alert Mediation
for Selective Inference in Vehicular Edge Systems" (UCC 2026). It is **not part of the
conference proceedings**; the paper is self-contained and summarizes this study in its
Discussion.

**Status.** This is a separate post-acceptance study with its own protocol, results and
package. It changes no table, number or verdict of the paper. Its metrics are not
comparable one-to-one with the paper's: the simulator contract, the configurations and
the selection procedure all differ.

## 1. Question

Under the same simulated stream, a common computation gate (MHEG), a per-frame guard
clock and the same alert budget, how do three families of alert decision compare?

- **S** — simple safeguard;
- **F** — safeguard with a freshness check;
- **M** — episodic mediation (EAML).

The comparison covers coverage, delay, alert load, alerts outside required events,
evidence quality and detector executions.

## 2. Environment (SC1)

SC1 keeps the generator's situations and random channels but makes the scenario
contract explicit:

- the reference score is the behavioral component, smoothed **causally** (trailing
  3-frame mean), plus an additive context term (rain 0.10, night 0.07, congestion 0.12);
- recipe parameters, including the persistent tail of critical recipes, are explicit
  and validated;
- borderline recipe L02 peaks at 0.40 instead of inheriting the critical floor;
- attention recipes form a contextual plateau;
- the communication reference (which episodes require an alert, and the matching
  interval `[onset, end of episode)`) depends only on the situation.

The gaze and lane-offset attributes inherited from the generator are still smoothed
with centered windows and enter the gate's change measure. This is declared and not
modified.

## 3. Protocol (registered before the search)

| Item | Value |
|---|---|
| Families | S, F, M; common MHEG (τΔ 0.004973, τH 0.60, max_skip 8; frozen, not recalibrated); per-trip guard with per-frame clock; θoff = θon − 0.03 |
| Necessary differences | F: freshness hold (8-frame provenance window, reuse share > ρmax) and refresh if age > 4. M: R_E over window W with OSSL, RISK triggers, quality hold and forced refresh (fixed E10 values outside the grid) |
| Grid (144 configurations per family) | θon {0.50, …, 0.75} × A_max {2, 3, 4} × gap {10, 20} frames × end persistence {10, 20} frames × one family factor (S: escalation {0.10, 0.20}; F: ρmax {0.45, 0.60}; M: W {4, 8}) |
| Search | development seeds 12001–12010 only (120 persona × seed clusters) |
| Feasibility | U90(alerts/trip) ≤ B and SAR ≤ 0.05; if none is feasible, this is recorded and no rule is relaxed |
| Selection | highest coverage (margin 0.01) → lowest delay (margin 0.05 s) → fewest alerts outside required events → fewest executions → lowest id |
| Budget | B = 2.5 primary (inherited engineering constraint); sensitivity B ∈ {2.00, 2.25, 2.50, 2.75, 3.00} |
| Freeze | code, configurations, selection and test analysis hashed before any test seed was generated |
| Test | seeds 13001–13020 (240 clusters), executed once; a lock prevents re-execution |
| Reading | a difference only if the 95% CI excludes 0; non-inferiority margins −0.02 (coverage) and +0.25 s (delay); no winner by a single metric; no re-tuning after the test |

There were no protocol deviations. The search used 2.9 CPU-hours and no paid services.

## 4. Results

**Development.** Every family had feasible candidates at every budget. Selected
configurations at B = 2.5:

| Family | θon | A_max | Family factor |
|---|---|---|---|
| S | 0.70 | 4 | escalation 0.20 |
| F | 0.70 | 4 | ρmax 0.45 |
| M | 0.70 | 3 | W 4 |

With A_max = 4, only 2 of 48 M configurations met U90 ≤ 2.5, against 6 for S and 6 for
F.

**Test (single run).** All 15 selections (3 families × 5 budgets) met the budget and the
SAR constraint. Selected configurations at B = 2.5 (mean over clusters):

| Measure | S | F | M |
|---|---|---|---|
| Coverage (abrupt / progressive) | 0.999 (1.000 / 0.999) | 0.999 (1.000 / 0.999) | 0.983 (1.000 / 0.967) |
| Delay among detected (s) | 1.687 | 1.689 | 1.745 |
| Alerts/trip (U90) | 2.449 (2.472) | 2.409 (2.429) | 2.466 (2.484) |
| Alerts outside required events/trip (all on borderline episodes) | 0.005 | 0.005 | 0.000 |
| Repeats within the required event/trip | 0.446 | 0.406 | 0.499 |
| Same-class redundant alerts/trip | 0.724 | 0.709 | 1.263 |
| SAR (12-frame window) | 0.013 | 0.000 | 0.021 |
| Detector executions/episode (of 96) | 42.59 | 42.62 | 42.59 |

**Paired contrasts at B = 2.5** [95% CI]:

- **M − S:**
  - coverage −0.016 [−0.018, −0.013] and delay +0.058 s [+0.054, +0.062]: both
    differences, both within the non-inferiority margins;
  - alerts outside required events −0.005/trip;
  - same-class redundancy +0.54/trip.
- **M − F:** similar to M − S.
- **F − S:**
  - coverage: no difference;
  - delay +0.001 s;
  - 0.04 fewer alerts/trip;
  - 0.42 refresh requests/trip;
  - +0.02 executions/episode.
- **Each family against its all-frames counterpart:** selective computation reduced
  executions by approximately 55.6%; coverage and detected-event delay satisfied the
  predeclared non-inferiority margins relative to the all-frame counterparts.
  - coverage differences: S 0.000 [0.000, 0.000]; F 0.000 [−0.000, +0.000];
    M +0.002 [+0.001, +0.002];
  - detected-event delay differences: S +0.000 s; F +0.001 s [+0.001, +0.002];
    M +0.002 s [+0.001, +0.003];
  - delay is computed only over detected events, whose sets may differ between a
    configuration and its counterpart.

**Post-test exploratory analysis (not pre-registered).** 149 of M's 160 misses
occurred after the trip's alert cap (A_max = 3) was exhausted, and 159 were
progressive. This is consistent with the selection rule landing on a lower cap for M,
but it was not tested.

## 5. Interpretation and limits

In SC1, after re-selecting configurations, the simpler safeguards were competitive. A
general superiority of mediation was not established. Because the environment, the
selection and the configurations differ from the paper's study, neither study isolates
a causal contribution of the EAML.

All differences are small in absolute terms. When the guard does not block, coverage
is near 1, so SC1 discriminates detection quality weakly. Differences arise from the
budget, the cap, repeats and delay.

Further limits:

- the inherited centered smoothing of two input attributes;
- the gate calibrated on the original scenario;
- a response model without mitigation and no outcome model;
- the robustness seeds 13101–13110 were not used.

## 6. Package and location

- **Code, logs and records:** git branch `studies/ev1-sc1-reselection` of the artifact
  repository, commit `d8079fd` (tag `ev1-study-d8079fd`).
  - protocol registered at `dbcc23b`;
  - freeze at `80b142e`;
  - test, analysis and report at `2eceb91`;
  - report wording fix at `d8079fd`.

  The branch contains `sc1/` (simulator contract) and `ev1/` (protocol, search log of
  4,320 runs, selection, test records, frozen analysis, tests and hashes), on top of
  the paper's artifact code.
- **Documents and results:** folder `supplementary/ev1_separate_study/` of the artifact
  release candidate v1.1.0.
- **Stand-alone package:** `ev1_reproducao_2eceb91.zip` (bundle and tree).
- **Commands:** `ev1/docs/EV1_REPORT.md` §7.

These identifiers are local until the repository is published.
