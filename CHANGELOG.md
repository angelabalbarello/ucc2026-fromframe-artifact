# Changelog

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
