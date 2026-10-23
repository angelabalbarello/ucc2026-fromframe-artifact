# Final-round analyses cited in the camera-ready (post hoc)

These scripts import the frozen E10/E11/K1 code and change nothing in it. All
results are post hoc on the holdout seeds and select nothing.

Terminology: the paper's **original scenario** is generator `v7`
(`pipeline_completo/synthetic_driver_risk_v7.py`, SHA-256/16 `efede62fe3aceed8`).
The **borderline-peak sensitivity analysis** is generator `v7_1`
(`synthetic_driver_risk_v7_1.py`, `fd9bd15e5299404e`), selected through
`experiments/k1_generator_correction/genswitch.py`. See
`docs/GENERATOR_SPECIFICATION_NOTE.md`.

Run from `artifact/` (Python ≥ 3.10, numpy):

| Paper item | Command | Output |
|---|---|---|
| Table VII, rows "peak" (guard clock, borderline-peak analysis) | `python -I experiments/e11_camera_ready/final_round/egs_audit_by_generator.py $PWD out.json v7_1 2` (~7 min) | `outputs/egs_audit_v7_1.json` |
| Control: same wrapper under v7 must equal `../outputs/egs_audit.json` | `python -I experiments/e11_camera_ready/final_round/egs_audit_by_generator.py $PWD out.json v7 2` | `outputs/egs_audit_v7.json` (max abs difference 0) |
| Table V, columns "peak" and A3 verdicts (gates from `raw_k1_holdout.json`) | `python -I experiments/e11_camera_ready/final_round/gates_by_generator.py $PWD` | `outputs/gates_by_generator.txt` |
| Table III (executed trace; seed 3001, P02, trip 1, episode 9) | `python -I experiments/e11_camera_ready/final_round/trace_a2_episode.py $PWD 3001 P02 1 9` and `python -I experiments/e11_camera_ready/final_round/trace_guard_state.py $PWD` | `outputs/trace_a2_3001_P02_t1_s9.csv`, `outputs/trace_guard_state.txt` |
| Sec. IV-B (latent peak per recipe, seed 3001) | `python -I experiments/e11_camera_ready/final_round/latent_peaks_by_recipe.py $PWD 3001` | `outputs/latent_peaks_seed3001.json` |
| Supplementary Tables S1 and S1b (`docs/SUPPLEMENTARY_TABLES.md`; reads existing outputs only) | `python -I experiments/e11_camera_ready/final_round/dataset_tables.py $PWD` | `outputs/table_S1_recipes.{csv,md}`, `outputs/table_S1b_personas.md` |
| Supplementary Table S2b and Secs. V-B, VII (range of B over which each candidate is admissible; frozen gates on existing outputs) | `python -I experiments/e11_camera_ready/final_round/budget_range.py $PWD` | `outputs/budget_range.{json,md}` |

Docstrings and comments in these scripts are in Portuguese.
