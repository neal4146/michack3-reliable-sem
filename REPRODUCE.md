# How to reproduce every result

Moved here from section 4 of the earlier README draft (commit `66fe28f`), unchanged, so that `README_ENTRY_DRAFT.md` can stay short. Section references below (§2, §5) are to that earlier draft. Commands added after it was written are at the end.

Run everything from the repository root. On Windows, use `.venv\Scripts\python.exe` for `python`. Only training, the prediction cache and the other-microscope check need a GPU; everything else runs on a CPU from the cached probability maps.

**Install** (versions used: Python 3.12.1, torch 2.14.1+cu126, `segmentation_models_pytorch` 0.6.0, timm 1.0.32, OpenCV 5.1.0 headless, numpy 2.5.5, scipy 1.18.1, pandas 3.1.2):

```
python -m venv .venv
python -m pip install -r requirements.txt          # the starter package (pip install -e .[dev]), incl. src/ours
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126   # torch for your own CUDA, first
python -m pip install -r requirements-entry.txt    # the other extra packages, pinned
```

**Data and starter baselines** (CPU):

```
python scripts/download_data.py                                               # 12 fields x 4 views, standard 1024 crops
python scripts/download_data.py --prepare-only --crop 0 --output data/processed_full   # full frames, for training
python scripts/run_baseline.py --data data/processed --output results/public --abstain
python scripts/run_baseline.py --data data/processed --output results/public_otsu --method otsu
python scripts/data_checks.py           # results/data_checks/: fractions, noise floor, registration
python scripts/label_alignment.py       # view-to-label offsets
python scripts/boundary_profile.py      # results/boundary/: grey level across the label edge
```

**Training and prediction cache** (GPU; 10–14 minutes per model on an RTX 4070 Laptop GPU, peak GPU memory 3580–3780 MiB as logged):

```
python -m ours.queue --stages outer0 inner0 outer12
```

This trains each model and then caches its probability maps (`runs/`, `cache/probs/`; both are not in the repository). One model at a time:

```
python -m ours.train --data data/processed --train-data data/processed_full --fold outer_AsCast --seed 0
python -m ours.predict --data data/processed --fold outer_AsCast --seed 0
```

The six D2 inner models were made one at a time, for `<fold>` in `inner_AsCast inner_Q980_0h_WC inner_Q980_9h_AC` and `<seed>` in `1 2`:

```
python -m ours.train --data data/processed --fold <fold> --seed <seed> --out-root runs --train-data data/processed_full --log-dir logs
python -m ours.predict --data data/processed --fold <fold> --seed <seed> --out-root runs --cache-root cache/probs
```

[TODO: a release of the trained weights or the cache, so that the CPU steps can run without training.]

**Experiments** (CPU, from the cache):

```
python -m ours.evaluate e1 --data data/processed --cache-root cache/probs --seeds 0 --out results/e1 --baseline-dirs results/public results/public_otsu
python -m ours.evaluate e1 --data data/processed --cache-root cache/probs --seeds 0 1 2 --out results/e10 --baseline-dirs results/public results/public_otsu
python scripts/inner_check.py
python -m ours.evaluate e2 --data data/processed --cache-root cache/probs --seeds 0 1 2 --out results/e2
python -m ours.evaluate e3 --data data/processed --cache-root cache/probs --seeds 0 1 2 --inner-seed 0 --out results/e3 --states bse_low bse_low+se_low bse_low+se_low+bse_high bse_low+bse_high
python -m ours.policy --data data/processed --cache-root cache/probs --risk-models results/e3/risk_models.json --seeds 0 1 2 --out results/e4 --baseline-dirs results/public results/public_otsu
python -m ours.policy --data data/processed --cache-root cache/probs --risk-models results/e3/risk_models.json --seeds 0 1 2 --out results/e4_bse_low_bse_high --baseline-dirs results/public results/public_otsu --arm bse_low bse_high
python -m ours.phase_errors --data data/processed --raw data/raw --cache-root cache/probs --seeds 0 1 2 --out results/e6
python scripts/e6_boundary_bands.py
python scripts/e7_dwell_rescue.py
python scripts/fig1_headline.py
python scripts/fig_error_cost_raw.py    # results/e4_figures/
python scripts/human_review_figs.py
```

D2 (post hoc), for `<s>` = 1 and 2, then E9 (post hoc):

```
python -m ours.evaluate e3 --data data/processed --cache-root cache/probs --seeds <s> --inner-seed <s> --out results/e3_seed<s> --states bse_low bse_low+se_low bse_low+se_low+bse_high bse_low+bse_high
python -m ours.policy --data data/processed --cache-root cache/probs --risk-models results/e3_seed<s>/risk_models.json --seeds <s> --out results/e4_seed<s> --baseline-dirs results/public results/public_otsu
python -m ours.policy --data data/processed --cache-root cache/probs --risk-models results/e3_seed<s>/risk_models.json --seeds <s> --out results/e4_seed<s>_bse_low_bse_high --baseline-dirs results/public results/public_otsu --arm bse_low bse_high
python scripts/e9_extrapolation_guard.py
```

E8 and E8b (post hoc; the two-seed ensembles use `--members 0 1` and so on), then E11 (post hoc):

```
python -m ours.ensemble build --members 0 1 2 --out cache/probs_ens/s012
python -m ours.ensemble e3 --ensemble cache/probs_ens/s012 --seed-features --out results/e8_ensemble/e3
python -m ours.ensemble e4 --ensemble cache/probs_ens/s012 --risk-models results/e8_ensemble/e3/risk_models.json --out results/e8_ensemble/e4 --baseline-dirs results/public results/public_otsu
python -m ours.ensemble e4 --ensemble cache/probs_ens/s012 --risk-models results/e8_ensemble/e3/risk_models.json --out results/e8_ensemble/e4_bse_low_bse_high --arm bse_low bse_high --baseline-dirs results/public results/public_otsu
python -m ours.ensemble e3 --ensemble cache/probs_ens/s012 --fixed-model seed_frac_spread --out results/e8b_fixed/e3    # then the two e4 commands with results/e8b_fixed
python scripts/e11_seed_spread_rule.py    # needs results/other_sem/roi_results.csv and results/e8_ensemble/e3
```

Independent check of E3 and E4 (prints the report kept as `results/verify/report_*.txt`); for D2, add `_seed<s>` to the three result folders:

```
python scripts/verify_e3_e4.py --e3 results/e3 --e4 results/e4 --e4-bse results/e4_bse_low_bse_high --data data/processed --cache-root cache/probs
```

The E1 and E2 tables were made with an earlier, uncommitted version of `evaluate.py` (see `results/README.md`); the current file reproduces their per-field results exactly (notebook below).

**Reproduction notebook.** `notebooks/02_reproduce_results.ipynb`, saved with its outputs, re-runs from the cache E1 (seed 0 and seeds 0–2), E2, E3, E4 (both orders), E6 and the E6 bands into a temporary folder and compares the 13 per-field CSV files it writes with those in `results/`: 8 of 8 PASS, largest numeric difference 0, 1.8 minutes on a CPU (needs `opencv-python-headless`). Without the data (or with `REPRO_DATA` set to an empty folder) it runs a CPU smoke test on the starter's synthetic data in about 6 minutes; its numbers mean nothing. That needs torch and `segmentation-models-pytorch` 0.6.0; the first run downloads the ResNet-34 ImageNet weights (about 85 MB).

**Other microscopes** (GPU; fetches 378 single files, images and masks, from the Zenodo archive by HTTP range, never the whole 4.3 GB archive; list in `results/other_sem/downloads.csv`):

```
python -I scripts/other_sem_fetch.py
python -I scripts/other_sem_eval.py
```

**One field, one command.** `ours.measure` runs the BSE-only rule (budget B100 by default) on one field, prints the fraction and the decision, and writes the card and overlay to `results/cards/`. For a field of the dataset, using the model that never saw its specimen (CPU with `--from-cache`; GPU or a slow CPU run without it):

```
python -m ours.measure --roi AsCast_Detail_Nital --from-cache
```

For image files of a new field (`--fold` names which trained model and risk models to use):

```
python -m ours.measure path/to/bse_low.png --high path/to/bse_high.png --fold outer_AsCast
```

Both forms were run in the working copy on 15 Dec: the dataset form on the GPU (about 8 s per field; decisions identical to the cards) and from the cache, and the image-file form on two grey 1024 × 1024 crops cut from the raw frames, which gave the same fraction and decision as the dataset form. Image files must have one grey channel. A fresh clone has no weights and no cache, so both forms need the training step first; the test suite itself passes on a fresh clone (220 passed, 1 skipped for missing data).

**Tests** (CPU): `python -m pytest`. Tests that need torch, OpenCV or the downloaded data are skipped when these are missing.

## Added later: E12, E13, E14 and the report tables

E12 reads `results/e3*/heldout.csv`, `results/e3*/calibration.csv` (seeds 0, 1, 2, so E3 and the D2 runs above come first), `results/other_sem/roi_results.csv` and the cached other-microscope maps in `cache/other_sem/` that `scripts/other_sem_eval.py` writes (GPU). Then, on a CPU from the caches, except E13, which runs the inner models in `runs/` (GPU if available):

```
python scripts/e12_seed_agreement_rule.py    # E12 -> results/e12_seed_agreement_rule/
python scripts/e12_verify.py                 # independent check of the 12-field numbers
python scripts/e14_training_thresholds.py    # E14 -> results/e14_training_thresholds/
python scripts/report_tables.py              # per-specimen tables, random controls, file IDs -> results/report_tables/
python scripts/e13_dwell.py --stage validate # E13 -> results/e13_dwell/
python scripts/e13_dwell_verify.py           # independent check of the E13 table
```

`scripts/e13_dwell.py --stage main` runs only if the validation passes; it did not (`results/e13_dwell/summary.md`).

## Added later: E15 (post hoc, trained with extra images)

Needs the other-microscope images in `data/other_sem/raw/` (`scripts/other_sem_fetch.py`) and a GPU for the first two steps. Run with `-I`, because the fetched images are untrusted files.

```
python -I -u scripts/e15_queue.py                       # 9 outer models, one at a time -> runs_e15/, logs/e15_training_log.csv
python -I -u scripts/e15_evaluate.py --check-starter    # the evaluation code on a starter-only model (needs runs/) -> results/e15_extra_images/starter_check.md
python -I -u scripts/e15_evaluate.py                    # fractions only, no maps -> results/e15_e1, e15_e12/heldout.csv, e15_other_sem
python -I scripts/e15_summary.py                        # tables next to the starter-only numbers, E12 rule and sweep
python -I scripts/e15_check.py                          # separate pandas recomputation of the E12 headline -> results/e15_e12/check.md
```
