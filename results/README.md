# Results

Small tables and figures only; probability maps, checkpoints and raw data are not in the repository.

- `e1/`: E1, single views, seed 0. `e1_seeds012/` and `e10/` are the same E1 run over seeds 0-2 (identical files, kept because both paths are cited in the logs).
- `e2/`: E2, fusion of two or more views.
- `inner_check/`: cross-fitted errors of the inner models on the training specimens.
- `public/`, `public_otsu/`: the starter's baselines.
- `figures/`, `human_review/`, `boundary/`: figures and diagnostics.
- `other_sem/`: robustness check on three other SEMs (same fields re-imaged; see `logs/proposed_deviations.md`, P2).
- `data_checks/`: data and label-alignment checks run before training.

The E1 and E2 tables were produced by `src/ours/evaluate.py` and `src/ours/fuse.py`. Those two files are committed separately, once the E3 and E6 code being added to them is finished. The sha256 of the code used for each run is in that run's `summary.json`.
