# Changelog

## Unreleased — correction candidate after v1.1.0 (local; not published, no tag, no DOI)
- Runtime correction: the EAML forced-refresh predicate uses the age since the last
  computation (`EdgePolicy.refresh_age_mode = "since_last_compute"`, default here) instead of
  the window-bounded age (`"window_truncated"`, the v1.1.0 behaviour, still available). The two
  coincide whenever W > max_skip_safe; with W <= max_skip_safe (EV1 family M with W=4) the
  v1.1.0 refresh was unreachable. Details, evidence and impact: `corrections/CHANGELOG.md`,
  `corrections/IMPACT_REPORT.md`, `corrections/RESULTS_BEFORE_AFTER.csv`.
- Paper results (A2, W=8, and all published variants) are unchanged; re-executed on the
  holdout 3001-3020 (original and peak scenarios) with 0 changed episodes.
- Documentation addenda (historical reports are not rewritten):
  `supplementary/ev1_separate_study/ADDENDUM_2026-12-14.md`, `corrections/U90_NOTE.md`.
- `artifact/MANIFEST.sha256` is kept as the v1.1.0 record; the two changed runtime files are
  listed in `corrections/CHANGED_FILES_VS_V1.1.0.txt` and asserted by the tests.

## v1.1.0 — published on 2026-12-07 (tag `v1.1.0` -> `88f577e`; GitHub release; Zenodo DOI 10.5281/zenodo.24956529)
The entry below was written before publication and is kept as written.

## v1.1.0 (release candidate, local; not published)
- Supersedes the v1.0.1 errata draft and includes it.
- Contains all evidence cited by the final camera-ready text: supplementary tables
  (`docs/SUPPLEMENTARY_TABLES.md`), final-round analyses (`e11_camera_ready/final_round/`:
  executed trace, guard clock under v7.1, gates by generator, range of B, latent peaks),
  errata (`docs/ERRATA.md`) and updated `docs/PROVENANCE.md`.
- Adds `supplementary/ev1_separate_study/` (separate study EV1; code on branch
  `studies/ev1-sc1-reselection`, commit `d8079fd`).
- Adds `tools/check_provenance.py` and copies of the v1.0.0 manifests in `manifests/`.
- `RELEASE_MANIFEST.sha256` is computed on a clean, line-ending-normalized checkout. The
  unpublished `dc16362` manifest (copied in `manifests/`) hashed one file
  (`final_round/outputs/trace_a2_3001_P02_t1_s9.csv`) with mixed line endings from a
  working tree; its content is unchanged.
- No frozen file, configuration or result changes; `artifact/MANIFEST.sha256` (33 frozen
  files) is unchanged.

## v1.0.1 (local draft, not published)
- `docs/ERRATA.md`: new section documenting non-causal (centered) smoothing in the synthetic
  generator (latent risk, gaze and lane-offset features). Documentation only: no code,
  configuration or result of v1.0.0 changes. Impact on metrics not quantified.
- `docs/ERRATA.md`: the manuscript described the gate's input variation as computed over a
  kinematic subset; the code averages over all 31 attributes.

## v1.0.0
- Release accompanying the UCC 2026 camera-ready version.
