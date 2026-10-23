# EV1 — separate re-selection study (not part of the paper's evaluation)

This folder documents **EV1**, a post-acceptance study run on a revised simulator contract (SC1). It is separate from the evaluation reported in the paper:
- it is not part of the conference proceedings;
- it changes no table, number or verdict of the paper, and its metrics are not to be mixed with the paper's;
- the paper summarizes it in one paragraph of the Discussion ("A separate re-selection study").

## Contents

| File | Content |
|---|---|
| `EV1_COMPANION_REPORT_EN.md` | Companion report in English: question, environment, protocol, results, limits |
| `EV1_PROTOCOL_ptBR.md` | Protocol registered before the search (Portuguese; commit `dbcc23b`) |
| `EV1_REPORT_ptBR.md` | Full report (Portuguese) |
| `EV1_DEVIATIONS.md` | Deviation log (empty: no deviations) |
| `results/` | Development selection, all 432 configuration summaries, single test run, post-test exploratory analysis (labelled) |
| `figures/` | Trade-off curves (development), budget sensitivity, test results |
| `logs/` | Progress logs of the search and of the single test run. They are listed in `ev1/outputs/SHA256SUMS` on the branch but excluded there by `.gitignore`, so they are kept here |
| `hashes/` | `PROTOCOL_HASHES.sha256` (registration), `FREEZE.sha256` (before test), `OUTPUTS_SHA256SUMS` (all outputs) |

## Code, logs and test records

They live on the branch `studies/ev1-sc1-reselection`, commit `d8079fd`, tag `ev1-study-d8079fd`. The branch adds `r1/`, `sc1/` and `ev1/` on top of the paper's artifact code (release v1.0.0 content, `dc16362`).

| Step | Commit |
|---|---|
| Protocol registered | `dbcc23b` |
| Freeze before the test seeds | `80b142e` |
| Single test run, frozen analysis, report | `2eceb91` |
| Report wording correction | `d8079fd` |

```
git checkout studies/ev1-sc1-reselection
python -m pytest -q sc1/tests ev1/tests
python -I ev1/src/search.py 2              # ~1.5 h on 2 cores (resumable)
python -I ev1/src/select_configs.py
python -I ev1/src/run_test.py 2            # refuses to run if ev1/outputs/test/TEST_LOCK exists
python -I ev1/src/analyze_test.py
```

To repeat the test in a clone, delete `ev1/outputs/test/`. Do not change any file listed in `ev1/docs/FREEZE.sha256`.
