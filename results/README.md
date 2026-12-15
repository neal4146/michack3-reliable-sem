# Results

Small tables and figures only; probability maps, checkpoints and raw data are not in the repository.

- `e1/`: E1, single views, seed 0. `e1_seeds012/` and `e10/` are the same E1 run over seeds 0-2 (identical files, kept because both paths are cited in the logs).
- `e2/`: E2, fusion of two or more views.
- `e3/`: E3, the reliability check (four states, three seeds).
- `e4/`: E4, the preregistered stop rule. `e4_bse_low_bse_high/`: the BSE-only arm (deviation D1 in PREREGISTRATION.md).
- `e4_figures/`: error against raw beam (dwell × pixels, relative to the fast scan) for both stop-rule orders.
- `e6/`, `e6_bands/`: E6, false carbide by true phase, and error near label edges at several band widths.
- `e7/`: E7, dwell rescue analysis.
- `cards/`: one card per region and run from the measure tool (`src/ours/measure.py`); `cards/INDEX.md` lists them.
- `inner_check/`: cross-fitted errors of the inner models on the training specimens.
- `public/`, `public_otsu/`: the starter's baselines.
- `figures/`, `human_review/`, `boundary/`: figures and diagnostics.
- `other_sem/`: robustness check on three other SEMs (same fields re-imaged; see `logs/proposed_deviations.md`, P2).
- `data_checks/`: data and label-alignment checks run before training.

Each run's `summary.json` records the sha256 of the code it used. The `src/ours/` files committed in `6615a7b` match the E3 and E4 runs exactly; since then only `card.py` (region cards, not used by E3 or E4) has changed, so its recorded hash refers to that commit. `evaluate.py` gained the E3 and E4 code after E1 and E2 were run, so the E1 and E2 hashes refer to earlier versions of that file that were never committed; `fuse.py` is unchanged since E2.
