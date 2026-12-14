# Release notes — proposal (not published; version number to be decided)

**Suggested label:** v1.1.1 if released as a correction of v1.1.0 (behaviour change limited to configurations with W ≤ 4). v1.1.0 remains the version that matches the published paper.

## Fixed
- **EAML forced-refresh age.** The forced-refresh rule ("window more than 60% reused and newest computation older than four frames") measured the age inside the decision window, so the age was capped at W. With W ≤ 4 the refresh could never fire. The rule now uses the age since the last computation (`EdgePolicy.refresh_age_mode = "since_last_compute"`). The previous behaviour is available as `"window_truncated"`.

## Impact
- **Paper results: unchanged.** A2 (W = 8) and every published variant have W > 4; the holdout 3001–3020 was re-executed (original and borderline-peak scenarios) with 0 changed episodes.
- **EV1 (separate study):** the mediation configurations with W = 4 change. With the selected configurations fixed, coverage, delay, load and budget verdicts are unchanged; M108's stale-alert rate falls from 0.021 to 0.013 and refresh requests rise from 0 to 0.42/trip (+0.05% executions). Re-applying the EV1 selection rule with the corrected age selects the same configurations at every budget.

## Documentation
- `supplementary/ev1_separate_study/ADDENDUM_2026-12-14.md`; `corrections/U90_NOTE.md` ("U90" is a one-sided 95% upper bound).

## Integrity
- `artifact/MANIFEST.sha256` is kept as the v1.1.0 record; the two changed runtime files are listed in `corrections/CHANGED_FILES_VS_V1.1.0.txt`. Frozen outputs are unchanged. New manifest: `corrections/CANDIDATE_MANIFEST.sha256`.
