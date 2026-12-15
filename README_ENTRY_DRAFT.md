# Know when to stop: carbide fraction from a fast SEM scan, and when another image is worth taking

*Draft of the entry README. It will replace the starter's `README.md`. One item marked [TODO] is an open decision.*

## 1. What this entry does

Per SEM field of high-chromium cast iron we measure the carbide fraction and accept it, take a slow scan, or abstain. From the fast backscattered-electron (BSE) image, a U-Net's mean error on held-out specimens is 3.09 pp over three training runs (2.43–3.60 pp), against 14.26 pp for the best starter control. With the BSE-only order (deviation D1, chosen after the single-view and fusion results) and risk models fitted once (inner seed 0), no field outside 5 pp was accepted in three runs, at 1.83–2.13 pp and 28–36 % of the beam of always scanning slowly. Refitted from new trainings (post hoc replication D2), the check accepted 1 and 2 fast-scan failures (5.2–8.6 pp off, all as-cast). The preregistered order (fast SE first) accepted 2 and 3 fields 6.2–19.6 pp off in two of three runs. A rule found afterwards that fits nothing (accept when three trainings agree within 1 pp; E11, post hoc) rejected all 10 fast-BSE failures among 35 images from three other microscopes, with no wrong accept. Three specimens, 12 fields: nothing is shown beyond this dataset.

## 2. Results at a glance

Leave one specimen out: train on two specimens, test on the four fields of the third, three times. Values are for training seeds 0, 1, 2. "Primary" is the preregistered analysis; D1 is a deviation chosen after the single-view and fusion results; D2, E8, E9, E11 and E12 are post hoc. All rows but the first use our segmenter.

| Policy | Error, all 12 fields (pp) | Wrong accepts (of 12) | Accepted (of 12) | Beam (× fast scan) |
|---|---|---|---|---|
| Control: starter training mean, no image read | 14.26 | 12 | 12 | 1.0 |
| Control: always fast BSE | 2.43, 3.24, 3.60 | 0, 2, 3 | 12 | 1.0 |
| Control: always fast BSE + fast SE, fused | 1.48, 3.20, 4.33 | 0, 2, 3 | 12 | 2.0 (1.0 if SE is free) |
| Control: always fast + slow BSE, fused ("always slow") | 1.47, 1.58, 1.53 | 0, 0, 0 | 12 | 26.0 |
| **Primary:** preregistered rule, fast BSE → fast SE → slow BSE → abstain | 2.20, 3.85, 4.42 | 0, 2, 3 | 12 | 3.27, 3.27, 3.38 (3.08 if SE is free) |
| **D1:** BSE-only rule, fast BSE → slow BSE → abstain | 1.86, 2.13, 1.83 | 0, 0, 0 | 12, 11, 11 | 7.25, 7.25, 9.33 |
| D1, no slow scan allowed | 2.43, 3.24, 3.60; accepted fields only 2.53, 2.67, 2.39 | 0, 0, 0 | 9, 9, 8 | 1.0 |
| Control for D1: slow scans at random, same beam | 2.07, 2.68, 2.57 | 0, 1.25, 1.25 | 12 | 7.25, 7.25, 9.33 |
| **D2, post hoc replication:** BSE-only rule, risk models refitted per seed | 1.86, 2.51, 2.82 | 0, 1, 2 | 12 | 7.25, 3.08, 3.08 |
| **D2, post hoc:** preregistered rule, refitted per seed | 2.20, 2.66, 3.44 | 0, 1, 3 | 12 | 3.27, 1.06, 3.15 |
| **E9, post hoc, found after D2:** BSE-only rule + extrapolation guard | 1.85, 2.10, 1.92 | 0, 0, 0 (0 in all five runs, by construction) | 11, 9, 9 | 9.33, 11.42, 9.33 |
| **E8, post hoc, fixed before D2:** BSE-only rule on the average of the three trainings (one result) | 2.44 | 1 | 12 | 3.08 |
| **E11, post hoc, description only on these fields:** accept if three trainings agree within 1 pp, else slow scan, else abstain (one result) | 2.05 | 0 | 9 | 7.25 |
| **E12, post hoc, these fields had been seen:** accept if the three trainings' range is at most 2.5 pp, else slow scan and the same test, else abstain (one result) | 1.97 | 0 | 12 | 7.25 |

How to read the table:

- **Error**: mean absolute error of the carbide fraction (pp) over all 12 fields, within a specimen, then over specimens (the starter's `summarize()`); abstained fields are scored with the estimate the rule had when it stopped ("forced answer"). **Wrong accepts**: accepted with an error above 5 pp; "always" policies accept every field; random row: mean over all equal-beam assignments.
- **Beam**: cost of the images taken over that of the 12 fast BSE images; cost is the starter's proxy, dwell × pixels, not time or dose. A slow scan costs 33 fast scans (Nital fields) or 20 (Vilella). Rules run at budget B100 (any field may get a slow scan); "no slow scan allowed" is B0.
- **Seeds.** In the primary and D1 rows the risk models were fitted once, on inner models of seed 0, so seeds 1 and 2 are secondary; seed 0 was the best run for the fast image. D2 refits them per seed; its seed 0 is the primary analysis. E9 (§5) blocks an accept when a risk-model feature lies outside its calibration range; its row is primary seed 0 and D2 seeds 1, 2. It was designed after seeing that the D2 wrong accepts were such cases, so its zero wrong accepts are no evidence. E8, E11 and E12 use the three trainings together, so each has one value. E11 fits nothing; its threshold was chosen after these 12 fields had been seen, so its row is a description, and its test is on other microscopes (below).
- **Random row**: the same number of slow scans per specimen as D1, given to random fields. All 24, 24 and 16 possible assignments are enumerated, so no sampling seed is involved. D1 is below the random mean on every seed, but 3 of 24, 3 of 24 and 1 of 16 assignments (D1's own included) do at least as well (best 1.79, 1.97, 1.83 pp). The same control for D2, E9 and E12 is in `results/report_tables/tables.md`; for E12 the random mean is 2.44 pp with 1.25 wrong accepts, against 1.97 pp and 0.
- **IoU** of the fast BSE mask is 0.851 on seed 0 (`results/e1/table1.md`). IoU is limited by view-to-label offsets of up to about 20 pixels in some regions, so we lead with the fraction error. The challenge author confirmed that these offsets are in the source data and that the starter does not correct them.

Sources: `results/e4*/` (`policy_results.csv`, `summary.json`), `results/e9_guard/table.md`, `results/e10/table1.md`, `results/e2/table2.md`; `results/e12_seed_agreement_rule/summary.md`, `results/report_tables/tables.md`; E3, E4 and D2 recomputed in `results/verify/`. Figures: `results/figures/fig1_headline.png`, `results/e4_figures/fig_error_cost_raw.png` (error against raw beam), `results/e3/figure3_all_seeds.png`, `results/e6/figure5.png`, `results/e7/figure_e7.png`.

### Per specimen, and wrong-stop rates

Each cell: error over the specimen's 4 fields (pp); wrong accepts of 4; slow scans of 4. Seeds 0, 1, 2. The starter's training mean is 14.26 pp off over all 12 fields.

| Policy | AsCast | Q980_0h_WC | Q980_9h_AC |
|---|---|---|---|
| Always fast BSE | 3.31, 3.87, 4.85; wrong 0, 1, 2; slow 0, 0, 0 | 1.06, 1.30, 1.25; wrong 0, 0, 0; slow 0, 0, 0 | 2.90, 4.55, 4.71; wrong 0, 1, 1; slow 0, 0, 0 |
| Always slow | 1.79, 1.84, 1.67; wrong 0, 0, 0; slow 4, 4, 4 | 0.92, 1.03, 1.07; wrong 0, 0, 0; slow 4, 4, 4 | 1.71, 1.88, 1.85; wrong 0, 0, 0; slow 4, 4, 4 |
| Primary | 3.37, 7.81, 7.81; wrong 0, 2, 2; slow 0, 0, 0 | 1.06, 1.30, 1.25; wrong 0, 0, 0; slow 0, 0, 0 | 2.16, 2.45, 4.21; wrong 0, 0, 1; slow 1, 1, 1 |
| D1 | 2.30, 2.71, 1.88; wrong 0, 0, 0; slow 2, 2, 3 | 1.06, 1.30, 1.25; wrong 0, 0, 0; slow 0, 0, 0 | 2.21, 2.38, 2.36; wrong 0, 0, 0; slow 1, 1, 1 |
| D2 (seeds 1, 2) | 3.87, 4.85; wrong 1, 2; slow 0, 0 | 1.30, 1.25; wrong 0, 0; slow 0, 0 | 2.38, 2.36; wrong 0, 0; slow 1, 1 |
| E9 | 2.30, 2.71, 2.18; wrong 0, 0, 0; slow 2, 2, 2 | 1.06, 1.24, 1.25; wrong 0, 0, 0; slow 0, 1, 0 | 2.18, 2.35, 2.33; wrong 0, 0, 0; slow 2, 2, 2 |
| E11 (one result) | 2.60; wrong 0; slow 2 | 1.21; wrong 0; slow 0 | 2.32; wrong 0; slow 1 |
| E12 (one result) | 2.40; wrong 0; slow 2 | 1.20; wrong 0; slow 0 | 2.31; wrong 0; slow 1 |

Wrong stops over all 12 fields and over the accepted ones:

| Policy | Wrong / all | Wrong / accepted | Abstained | Error, accepted only (pp) |
|---|---|---|---|---|
| Always fast BSE | 0/12, 2/12, 3/12 | 0/12, 2/12, 3/12 | 0/12, 0/12, 0/12 | 2.43, 3.24, 3.60 |
| Always slow | 0/12, 0/12, 0/12 | 0/12, 0/12, 0/12 | 0/12, 0/12, 0/12 | 1.47, 1.58, 1.53 |
| Primary | 0/12, 2/12, 3/12 | 0/12, 2/12, 3/12 | 0/12, 0/12, 0/12 | 2.20, 3.85, 4.42 |
| D1 | 0/12, 0/12, 0/12 | 0/12, 0/11, 0/11 | 0/12, 1/12, 1/12 | 1.86, 2.39, 2.08 |
| D2 (seeds 1, 2) | 1/12, 2/12 | 1/12, 2/12 | 0/12, 0/12 | 2.51, 2.82 |
| E9 | 0/12, 0/12, 0/12 | 0/11, 0/9, 0/9 | 1/12, 3/12, 3/12 | 2.06, 2.53, 2.36 |
| E11 (one result) | 0/12 | 0/9 | 3/12 | 2.62 |
| E12 (one result) | 0/12 | 0/12 | 0/12 | 1.97 |

Full tables: `results/report_tables/tables.md` (`scripts/report_tables.py`).

### Error against coverage, thresholds from the training specimens only

![Error and wrong accepts against accepted fields](results/e14_training_thresholds/figure_e14.png)

The stop rule uses a fixed 5 pp limit. Here the accept threshold of each fold is instead read off its 8 cross-fitted training fields, for the fast BSE image alone (E14, post hoc; `results/e14_training_thresholds/table.md`). Each point accepts the k best-scored of the 8 training fields, k = 1 to 8; the star is the loosest threshold with no wrong accept among them.

| Score | Accepted at the star | Wrong accepts | Error, accepted (pp) | Over the whole curve |
|---|---|---|---|---|
| Primary risk models, seeds 0, 1, 2 | 4/12, 3/12, 3/12 | 0, 0, 0 | 2.72, 1.15, 0.87 | No wrong accept until the loosest threshold (1 on seeds 1 and 2) |
| Refitted per seed (D2), seeds 1, 2 | 11/12, 8/12 | 1, 2 | 2.77, 3.05 | At least 1 wrong accept at every threshold |
| Range of the three trainings | 7/12 | 0 | 2.12 | No wrong accept up to 8/12 accepted, then 1 |

A stricter threshold does not repair the refitted check: it gives AsCast_Detail_Nital, a field it should reject, a predicted error of 0.00 pp on both seeds. The ranking by held-out score, with the random, best and worst orders, is in `results/e4/figure_risk_coverage.png`.

### Confident errors

| Field | Rule | Read | Reference | Error (pp) | Signal at the time |
|---|---|---|---|---|---|
| AsCast_Detail_Nital, seed 2 | D2, fast BSE | 70.6 % | 62.0 % | +8.58 | Predicted error 0.00 pp ([card](results/cards/confident_errors/d2_AsCast_Detail_Nital_seed2.png); seed 1: +5.95 pp, also 0.00 predicted) |
| AsCast_Overview_Nital, seed 2 | Primary, fast BSE + fast SE | 60.7 % | 41.1 % | +19.61 | Predicted error 1.37 pp ([card](results/cards/preregistered/seed2/AsCast_Overview_Nital.png)) |
| Q980_9h_AC_Overview_Vilella on the Zeiss, slow BSE | E11 | 15.7 % | 21.6 % | −5.88 | The three trainings agree within 0.16 pp (standard deviation) |

### Scorecard of the preregistered hypotheses

| | Prediction (`PREREGISTRATION.md` §3) | Verdict | Deciding numbers | File |
|---|---|---|---|---|
| H1 | U-Net from `bse_low` alone beats 14.26 pp; target 5 pp | Held | 2.43 / 3.24 / 3.60 pp on seeds 0 / 1 / 2 | `results/e10/table1.md` |
| H2 | Adding fast SE reduces error more per unit cost than adding slow BSE | Not supported | Adding `se_low`: 2.43 → 1.48, 3.24 → 3.20, 3.60 → 4.33 pp. Adding `bse_high`: → 1.47, 1.58, 1.53 pp. Per unit of beam SE wins on seed 0 only, and that gain is smaller than the range over seeds, which §4 of the preregistration says we do not claim | `results/e2/table2.md` |
| H3 | Slow scan helps only where the fast-scan error is noise at phase boundaries | Not supported | The rank correlation between the share of the fast-scan error within 2 px of a label edge and the error the slow scan removes is −0.446 over 36 region-seeds (−0.182 on seed 0); H3 predicts a positive one. The failures above 5 pp on Detail fields are not at label edges (Q980_9h_AC_Detail_Nital, seed 2: −9.49 pp, of which −0.65 pp within 0.38 µm of an edge), and the slow scan removes them (+0.34 pp from `bse_high`) | `results/e7/table_e7.md`, `results/e6_bands/table.md` |
| H4 | Detector disagreement predicts error better than the starter's three features | Not supported | At `bse_low+se_low`, seed 0: mean \|predicted − actual error\| 6.28 pp for disagreement alone, 6.63 pp for the starter's features, 4.68 pp for a constant. Rank correlation within folds −0.20 for disagreement, +0.33 for the starter's features. Same pattern on seeds 1 and 2. In the D2 refits (post hoc) disagreement alone has the smaller mean error (3.39 and 3.84 against 5.58 and 5.79 pp) | `results/e3/summary.json`, `results/e3_seed*/summary.json` (`h4`) |
| H5 | False carbide in heat-treated specimens falls on secondary carbides | Not supported where testable | Detail fields, seed 0: secondary carbides hold 0.4 % (Q980_0h_WC) and 0.0 % (Q980_9h_AC) of false-carbide pixels against 6.1 % and 13.2 % of the non-carbide area. In Overview fields secondary carbides are merged into the matrix class, so H5 cannot be tested there | `results/e6/table_e6.md` |
| H6 | As-cast worst, Q980_0h_WC middle, Q980_9h_AC best | Partly | `bse_low`, seed 0: AsCast 3.31, Q980_9h_AC 2.90, Q980_0h_WC 1.06 pp. As-cast is worst on seeds 0 and 2, not on seed 1 (Q980_9h_AC 4.55 against AsCast 3.87 pp). Q980_0h_WC, predicted middle, is easiest on every seed | `results/e1/table1.md`, `results/e3/summary.json` (`per_seed`) |

### Three things the table does not show

**The check at the first image worked for one fit, not when refitted.** With the inner-seed-0 risk models the `bse_low` check rejected all five fast-scan failures (seeds 1, 2) and five fields within 5 pp (3, 1, 1 on seeds 0, 1, 2); a constant model would have accepted all five failures, the starter's image-quality features three. Refitted per seed (D2) it rejected 1 of 2 and 1 of 3 (§5). Soft Dice Confidence is in the chosen model in 9 of 12 fold-states (8 and 9 in D2; `results/e3*/table_e3.md`).

**Two kinds of fast-scan error** (§5). Errors that change between training runs, away from label edges (seed 2: AsCast_Detail_Nital +8.58 pp, Q980_9h_AC_Detail_Nital −9.49 pp), are removed by the slow scan. Stable under-calls near label edges (AsCast_Detail_Vilella 2.85–4.66 pp low, both Q980_9h_AC Overviews 3.58–4.82 pp low) are accepted at the fast scan in 14 of 15 field-runs (primary and D2): inside 5 pp here, but the check would not flag a slightly larger bias of this kind.

**Other microscopes are harder, and disagreement between trainings flags them.** On the same fields re-imaged on three other SEMs, without retraining (extension P2, after E1 had been seen), the fast BSE error is 1.55, 9.70 and 13.59 pp. The fitted stop rule has not been run on these images. A rule that fits nothing has (E11, post hoc; its 1 pp threshold was fixed after the 12 main fields had been seen and before any seed spread of these images was computed): take the mean of the fractions from the three trainings and accept if their standard deviation is at most 1 pp. Of 35 fast BSE images, 10 are outside 5 pp. None of the 10 was accepted; 19 images within 5 pp were accepted (mean error 1.91 pp, against 7.37 pp for all 35) and 6 within 5 pp were not. The image read as almost all carbide was not accepted (spread 2.08 pp). Over all 189 images (BSE, SE and InLens, fast and slow), 46 of 55 failures were not accepted; 8 of the 9 wrong accepts are SE or InLens images of the as-cast specimen, an error that all three trainings share (§5; `results/e11_seed_spread_rule/table.md`).

## 3. Method

1. **Segment.** One U-Net (ResNet-34 encoder with ImageNet weights, `segmentation_models_pytorch` 0.6.0, one input channel) is trained on all four views (`bse_low`, `bse_high`, `se_low`, `se_high`) of the full frames of the two training specimens. 4000 steps, batch 8, 512 px patches, BCE + soft Dice. Pixels within 2 px of a label edge are left out of the loss, because some views sit several pixels off the label. There is no validation set and no early stopping. At test time the standard 1024 × 1024 crop is z-scored over itself, the sigmoid output is averaged over 8 flips and rotations, and the fraction is the share of pixels with p > 0.5. All settings are in `PREREGISTRATION.md` §4.
2. **Fuse.** When a second image is taken, its probability map is shifted onto the fast BSE map by the integer shift (within ±32 px) with the highest normalised cross-correlation, and the maps are averaged. If the peak is below 0.3 or on the edge of the search window, the two fractions are averaged instead. No label is used.
3. **Check.** For each held-out specimen and each set of images acquired so far, a ridge regression on at most two image-only features predicts the absolute error of the estimate, in pp. It is chosen and fitted only on cross-fitted predictions for the two training specimens: the four fields of each are predicted by an "inner" model trained on the other one, which gives 8 fields per fold. Candidates are every single feature and every pair, chosen by leave-one-field-out error: 15 feature models plus a constant (the mean cross-fitted error) when only BSE images are in hand, 28 feature models when SE is in hand too. A feature model is used only if it beats the fallback (the constant, or with SE the disagreement alone). Features: share of pixels with 0.3 < p < 0.7 (`uncertain_share`); fraction at p > 0.4 minus fraction at p > 0.6 (`thr_sens`); boundary length per crop pixel (`boundary_len`); Soft Dice Confidence 2Σ(p·y)/Σ(p + y) with y = 1[p > 0.5] (`sdc`, Borges et al.); standard deviation of the fraction over the 8 test-time transforms (`tta_spread`); and, with both detectors, |f_BSE − f_SE| and the share of pixels where the two masks differ (`disagree_frac`). Fractions in the features are on a 0–1 scale.
4. **Decide.** The rule, for the BSE-only arm:
   1. Take `bse_low`. Accept if the predicted error is at most 5 pp.
   2. Otherwise, if the budget allows, take `bse_high`, fuse, and accept if the predicted error is at most 5 pp.
   3. Otherwise abstain.

   The fitted rule of one fold (inner seed 0), copied from `results/e4_bse_low_bse_high/table3.md`, which also gives the other two folds (preregistered arm: `results/e4/table3.md`; D2 refits: `results/e4_seed*/table3.md`):

   ```
   outer_AsCast (held-out AsCast):
   - stage 1, bse_low: predicted error = max(0, 2.406 + 1.634 x (thr_sens - 0.01083) / 0.008583 - 1.096 x (tta_spread - 0.007874) / 0.01423) pp; accept if at most 5 pp, otherwise request bse_high if the budget level allows it, else abstain
   - stage 2, bse_low+bse_high: predicted error = max(0, 1.72 - 1.24 x (sdc - 0.9564) / 0.02907) pp; accept if at most 5 pp, otherwise abstain
   ```

   The rule sees a field's images only through the starter's `Replay`, one requested view at a time, and never sees a label.
5. **Report.** Every step is written to `results/e4*/decision_log.csv`. `python -m ours.measure` runs the same rule on one field and writes a one-page card (views, mask, fraction, decision and its reason) and an overlay; `results/cards/INDEX.md` lists the 51 cards (BSE-only rule, 12 fields, seeds 0–2; preregistered rule, the four fields where it asked for another image; three label-free cards); two D2 wrong accepts are in `results/cards/confident_errors/`. A card's predicted error is a point estimate. Each card also prints the preregistered plain error bound (preregistration §9): the largest cross-fitted error seen at that state on the training specimens, i.e. the largest `error_pp` of the fold's 8 rows in `results/e3/calibration.csv` (pp):

   | Fold (held-out specimen) | `bse_low` | `bse_low+se_low` | `bse_low+se_low+bse_high` | `bse_low+bse_high` |
   |---|---|---|---|---|
   | AsCast | 5.61 | 3.93 | 4.55 | 5.37 |
   | Q980_0h_WC | 27.26 | 27.54 | 27.26 | 12.74 |
   | Q980_9h_AC | 15.03 | 18.71 | 12.85 | 7.03 |

   All 12 held-out fields (seed 0, `bse_low`; `results/e3/heldout.csv`) lie within their fold's bound, but a bound of 15–27 pp is too loose to act on.

## 4. How to run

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

## 5. Honest accounting

### Preregistration

`PREREGISTRATION.md` was written on Mon 14 Dec 2026 at 16:46 EST, before any model was trained. Its SHA-256 (`8fa5131b6426421d420442663d35464d21ada5ae94e1df9eed084d64511adc25`) was recorded at 16:49:48 EST in `logs/prereg_sha256.txt`; an earlier hash at 16:48:49 EST belongs to the same text before its edit-time line was corrected. The first training started at 16:50:24 EST. The file was committed as `dbf4c5f` at 16:55:08 EST, and the first held-out evaluation (E1) ran at 17:28:05 EST. Sections 1–11 are unchanged since; only the Deviations section has been edited. Commit dates and the hash file are set on the local machine. The local record (`git reflog show origin/main`) shows the first push of this clone to `github.com/neal4146/michack3-reliable-sem` on Tue 15 Dec at 00:57:44 EST, carrying `dbf4c5f`, after E1–E4 had been run. Until then the preregistration's time rests on our own records; the hosting site's record of that push is the public timestamp.

Before the settings were fixed, the images and masks of all three specimens were inspected for the data checks (§9 below). Each specimen is the held-out specimen of one fold, so this was a look at test masks. Nothing was fitted to it (`PREREGISTRATION.md` §1).

### Deviations and extensions

- **D1, BSE-only arm.** Proposed Mon 14 Dec, 19:41 EST (`logs/proposed_deviations.md`, P1), after E1 (17:28) and the seed spread (19:31), before any fusion result. E2 (fusion) ran at 19:52. D1 was approved on Tue 15 Dec at 00:46 EST, recorded in `PREREGISTRATION.md` (SHA-256 `4a8e31bf…`, 00:46:36 EST) and committed as `f441f49` (00:47 EST), before E3 (00:52) and E4 (00:55–00:56) were run. It is post hoc with respect to the single-view and fusion results. Claims about the preregistered rule come from the preregistered order only.
- **D2, matched-seed replication.** Entered in `PREREGISTRATION.md` on Tue 15 Dec at 01:06 EST (SHA-256 `b7463ae7…`, 01:05:52 EST; commit `73244e3`, 01:07 EST), before any inner model of seed 1 or 2 was trained; Neal approved it at 01:18 EST, after that training had started and before any result existed (`logs/proposed_deviations.md`). E3 and E4 were repeated once (02:34–02:36 EST, unchanged code) with risk models fitted on inner models of the same seed. Post hoc with respect to everything through E7; reported beside the primary analysis, not instead of it (§2; "What went wrong"). A separately written script that imports nothing from `src/ours` (`scripts/verify_e3_e4.py`) recomputed every feature and error from the cached maps and labels, refitted every candidate model and re-derived every decision and summary number, for the primary analysis and both D2 runs: 0 mismatches (`results/verify/`).
- **P2, other microscopes.** An extension recorded as a proposal in `logs/proposed_deviations.md`, not entered in the Deviations section of `PREREGISTRATION.md`. No retraining; finished on 14 Dec at 20:14 EST, after E1 had been seen; the file list was fixed before any file was fetched. On the same 12 fields re-imaged on three other SEMs (189 images; `results/other_sem/summary.md`) the fast BSE error is 1.55 pp on a Helios G4 PFIB, 9.70 pp on a Zeiss Gemini and 13.59 pp on a VEGA3 (means over seeds). One VEGA3 fast BSE image (file 190, Q980_9h_AC_Detail_Vilella) is read as 95.5–99.9 % carbide against 19.3 %, yet its test-time spread, averaged over the three runs, is only at the 43rd percentile of the 189 images. The fitted stop rule has not been run on these images; the unfitted rules E11 and E12 have.
- **P3 / E8, seed ensemble (run after D2; a negative result).** Also an extension recorded only as a proposal, not entered in the Deviations section. Choices fixed on 15 Dec at 01:49–01:50 EST, before any ensemble number existed and before D2 was run (`logs/e8_choices_before_run.md`): average the maps of the three training seeds of each fold, add two image-only measures of seed agreement (spread of the fraction, mean pairwise Dice) as candidate features, calibrate on inner ensembles, repeat E3 and E4; a variant, E8b, uses no selection (a ridge on the seed spread alone). Agreement between ensemble members is a simple and strong failure detector in a published comparison for segmentation (Zenk et al. 2024). E8 is post hoc: seed spread was seen to rank held-out error (0.63), and which fields fail on which seed is known. Run once at 02:43–02:51 EST (`results/e8_ensemble/`, `results/e8b_fixed/`, two-seed ensembles in `results/e8_ensemble_pairs/` and `results/e8b_fixed_pairs/`). The code is a new file, `src/ours/ensemble.py`; with one member and the new features off it reproduces E3 and E4 for seed 0 exactly. The average of three trainings reads the fast image with 2.94 pp error and 2 fields outside 5 pp (AsCast_Detail_Nital +6.51 pp, Q980_9h_AC_Detail_Nital −6.20 pp). In both orders, with selection and without, the fitted check rejects the second and accepts the first at the fast scan: 1 wrong accept, coverage 1.00, 2.44 pp at 3.08 × beam (BSE-only order). The two-seed ensembles give 1 wrong accept each with selection (2.28–2.70 pp) and 1, 0 and 2 without. In the as-cast fold the calibration fields with the largest errors have a small seed spread (0.2–0.3 pp), so a model fitted on them does not treat a large spread as a warning.
- **E9, extrapolation guard (post hoc, found after D2).** Accept only if the predicted error is at most 5 pp and no feature of the fold's chosen risk model lies outside the range of its 8 calibration fields; otherwise treat the field as rejected. Nothing is refitted. Designed at 02:38 EST, after the D2 wrong accepts and the extrapolation flags in `heldout.csv` had been seen; computed once at 02:39 (`results/e9_guard/`); without the guard it reproduces all 600 `ours@` rows of E4. BSE-only order, B100: no wrong accept in the primary analysis (seeds 0, 1, 2) or D2 (seeds 1, 2); coverage 0.75–0.92; 4 or 5 slow scans of 12 (raw beam 9.33–11.42 ×, against 26 × for always slow); error 1.82–2.12 pp. In the preregistered order 2–3 wrong accepts remain on seeds 1 and 2, as the fused BSE + SE failures are not extrapolations (in D2 seed 1 it adds one). It abstains in every run on Q980_9h_AC_Detail_Vilella, a field within 0.4 pp, because that field is cleaner than any calibration field and the guard is two-sided. Because the guard was found by looking at the failures it removes, the removed wrong accepts are not evidence; its cost is the information.
- **E11, fixed seed-spread threshold (post hoc exploration).** Nothing is fitted: the estimate is the mean of the fractions from the three trainings, accepted if their standard deviation is at most 1.0 pp (one fifth of the tolerance). The threshold was written down at 02:47 EST (`logs/e11_choices_before_run.md`), after the seed spreads of the 12 main fields and of the 24 cross-fitted rows had been seen and before any seed spread of the other-microscope images had been computed; the note was committed after the computation (02:48 EST). On the main fields it is therefore a description: 9 fields accepted at the fast scan, all within 5 pp; the other 3 get a slow scan and are then abstained, although their fused errors are 0.14–1.98 pp; no wrong accept, coverage 0.75, 2.05 pp at 7.25 × beam. On the other-microscope images (same fields and labels, new instruments; `results/e11_seed_spread_rule/`): fast BSE, 35 images, 10 outside 5 pp, none of them accepted, 19 accepted within 5 pp, 6 within 5 pp not accepted; all BSE images, 71, of which 15 of 16 failures were not accepted (the exception is Q980_9h_AC_Overview_Vilella on the Zeiss, slow scan, −5.88 pp, spread 0.16 pp); all 189 images, 46 of 55 failures not accepted, 64 % accepted, mean error of the accepted 1.80 pp against 5.98 pp for all. Disagreement between trainings marks images on which the trainings diverge; it cannot mark an error they share. It needs three trainings, which cost computing time, not beam time.
- **E12, seed-agreement stop rule (post hoc).** E11's idea as a full two-step rule, nothing fitted: accept the fast BSE estimate (mean of three trainings) if their range is at most τ, else take the slow BSE, fuse, and accept if the three fused fractions agree within τ, else abstain. Choices fixed on 15 Dec at 12:00 EST (`logs/e12_choices_before_run.md`), computed at 12:05, after all errors and seed spreads of the 12 fields had been seen; τ = 2.5 pp was not specified in advance, so the sweep from 1.0 to 4.0 pp is the result. On the 12 fields: no wrong accept at any τ; 9 of 12 accepted at τ ≤ 1.5, 11 at 2.0, 12 from 2.5 pp; 1.97 pp at 7.25 × beam at τ = 2.5. Three fields are accepted 4.0–4.7 pp off, an error the trainings share, so the zero holds by only 0.31 pp (largest accepted error 4.69 pp). On the 35 fast BSE images of the other microscopes: no wrong accept for τ ≤ 3.0 (largest accepted error 4.94 pp), 2 at 3.5 and 3 at 4.0; at 2.5 pp 27 of 35 are accepted, at 2.03 pp. On the 24 cross-fitted training rows there are 2 wrong accepts at every τ up to 3.0 (the shared Q980_9h_AC Overview under-call) and 3 from 3.5 (`results/e12_seed_agreement_rule/summary.md`).
- **E14, thresholds from the training specimens (post hoc description).** Asked for by the challenge author on 15 Dec. Choices fixed at 15:10 EST (`logs/e14_choices_before_run.md`), run at 15:11. Result in §2. No rule was chosen from it.

### Choices fixed before each run

- **E3** (`logs/e3_choices_before_run.md`, 14 Dec 23:40 EST, addenda 00:37 and 00:46 EST): the states scored, ridge only, the selectable features (the starter's three features are a comparison only), every single feature and pair as candidates, the fallbacks, the Soft Dice Confidence formula, the H4 comparison, seed 0 primary. An independent read-only audit of the code before the run found no leakage; the pre-scoring predictions were hashed before any held-out label was read (`results/e3/summary.json`, `pre_score_sha256`).
- **E4** (`logs/e4_choices_before_run.md`, 15 Dec 00:12 EST): budget levels as caps per specimen, processing order, the frozen E3 models, the controls, the equal-cost random arm and random abstention, forced-answer scoring.
- **D2** (`logs/d2_choices_before_run.md`, 15 Dec 01:42 EST): commands, unchanged code, one run per seed, what is reported, the cross-check, and the reading that a wrong accept of the BSE-only order is stated next to the headline claim (§1), not in a footnote.
- **E8** (`logs/e8_choices_before_run.md`, 01:49 EST, addendum 01:50): see P3.
- **E9** (`logs/e9_choices_before_run.md`, 02:38 EST): the guard, nothing refitted, one computation, no second variant.
- **E11** (`logs/e11_choices_before_run.md`, 02:47 EST, with a correction added at 02:50 about what had been seen): the estimate, the 1.0 pp threshold, one threshold only, the test set.
- **E12** (`logs/e12_choices_before_run.md`, 12:00 EST) and **E14** (`logs/e14_choices_before_run.md`, 15:10 EST): see above.

### Every look at held-out results before a decision was fixed

From `logs/held_out_looks_review_2026-12-14.md`, the preregistration and the D2, E8, E9, E11, E12 and E14 choices files. Times are EST.

1. Mon 14 Dec, before 16:46: images and masks of all specimens, for the data checks.
2. 17:28: E1, seed 0 (the preregistered first evaluation).
3. 18:51: error maps of held-out fields, seed 0 (`results/human_review/`). One statistic: 88 % of the `se_low` false-carbide pixels in AsCast_Overview_Nital lie on austenite.
4. 19:31–19:34: E1 over seeds 0–2 (`results/e10/`), and one review command on it. Rank correlation of the seed spread of the `bse_low` fraction with its error: 0.63. Rank correlation of unaligned detector disagreement with the `bse_low` error: 0.43–0.71 by seed (and 0.76–0.90 with the larger of the BSE and SE errors).
5. 19:52: E2 (fusion), seeds 0–2, including the alignment peaks.
6. 20:14: other-microscope check. Rank correlations of three candidate features (test-time spread, uncertain share, threshold sensitivity) with error: 0.73, 0.78 and 0.77 over 567 image-seed records; 0.59 within the VEGA3.
7. 23:40: E3 choices fixed.
8. 23:41–23:45: a re-analysis of item 6, after the E3 choices were fixed: within-group correlations 0.71 / 0.77 / 0.78; the worst VEGA3 image at the 43rd percentile of test-time spread and the 75th of uncertain share.
9. Tue 15 Dec, 00:12: E4 choices fixed. 00:46: D1 approved.
10. 00:52–00:58: E3, E4 (both orders) and E6; then the E6 bands and E7 (tables written 01:04 and 01:36). 01:06: D2 entered.
11. 01:42: D2 choices fixed. 01:49–01:50: E8 choices fixed.
12. 02:34–02:36: D2 run and read. 02:37: extrapolation flags in `heldout.csv` read for the accepted fields.
13. 02:38: E9 choices fixed. 02:39: E9 computed.
14. 02:43–02:51: E8 and E8b run and read. 02:46: seed spreads of the 12 held-out and the 24 cross-fitted fast-scan rows read. 02:47: E11 choices fixed. 02:48: E11 computed.
15. About 11:55: the per-seed fast and fused estimates of the 12 fields printed again. 12:00: E12 choices fixed. 12:05: E12 computed.
16. 15:10: E14 choices fixed. 15:11: E14 computed.

Not looks at held-out results: the inner-model check (19:30; cross-fitted errors on training specimens) and the boundary diagnostic (20:20; labels and slow-scan images, no model output).

What these looks affect. Seed disagreement was seen to rank held-out error, so it was not used as a risk feature in E3; E8 uses it knowingly. Detector disagreement (the preregistered fallback and the subject of H4) had been seen to correlate with held-out error before E3 ran. The E3 feature list was fixed after item 6. The BSE-only arm was motivated by items 2–4. D2 is post hoc with respect to items 2–10, and E9 was designed after item 12. The E11 threshold was chosen after the spreads in item 14 had been seen, so only its other-microscope counts are a test. E12 and E14 came after everything else and are descriptions.

### What went wrong

**The preregistered order failed (H2).** It asked for the fast SE image next, and on seeds 1 and 2 it accepted five fields outside the tolerance:

| Seed | Field | Fast BSE alone (pp) | Accepted with | Error accepted (pp) | Predicted (pp) |
|---|---|---|---|---|---|
| 1 | AsCast_Detail_Nital | +5.95 | fast BSE + fast SE | +6.16 | 1.10 |
| 1 | AsCast_Overview_Nital | +2.39 | fast BSE + fast SE | +17.96 | 1.43 |
| 2 | AsCast_Detail_Nital | +8.58 | fast BSE + fast SE | +7.05 | 1.21 |
| 2 | AsCast_Overview_Nital | +5.17 | fast BSE + fast SE | +19.61 | 1.37 |
| 2 | Q980_9h_AC_Detail_Nital | −9.49 | fast BSE + fast SE + slow BSE | −7.50 | 4.15 |

Sources: `results/e4/policy_results.csv`, `results/e6_bands/table.md`. In four of the five the check was right to reject the fast BSE estimate; in the fifth (seed 1, AsCast_Overview_Nital) the fast estimate was already within tolerance. In every case it then trusted a fused estimate that was still outside 5 pp, and in two cases much worse than the fast image alone.

The cause is the fast SE image of the as-cast specimen. From `se_low` alone, AsCast_Overview_Nital reads +18.6, +33.5 and +34.1 pp on seeds 0, 1, 2, and on seed 0, 88 % of its false carbide pixels lie on austenite (`results/human_review/1_se_failure_AsCast_Overview_Nital.png`). After etching, SE contrast comes mostly from surface relief, and austenite and carbide both stay smooth, so they look alike. BSE contrast follows the mean atomic number: the Cr-rich carbide backscatters less than the Fe-rich matrix and looks darker (Sánchez et al. 2012). The risk model of the as-cast fold was fitted on two heat-treated specimens, whose cross-fitted SE errors were small (1.37 pp, against 7.08 pp held-out on seed 0; `results/inner_check/summary.md`), so it had never seen this failure. On seeds 1 and 2 the SE map of AsCast_Overview_Nital could not be aligned (peaks 0.154 and 0.140), and the estimate fell back to the mean of the two fractions. These two cases and one more fallback (Q980_9h_AC_Detail_Nital, seed 2) are the three worst SE fusions in E2. A failed alignment looks like a label-free warning sign, but it was seen on held-out data, so a rule built on it would be post hoc.

**The check at the first image did not hold up when refitted (D2).** With the inner-seed-0 risk models the BSE-only rule took 3, 3 and 4 slow scans on seeds 0, 1, 2 and accepted no field outside 5 pp. Refitted per seed, it took 1 slow scan on seeds 1 and 2 each and accepted at the fast scan AsCast_Detail_Nital on seed 1 (+5.95 pp, predicted 0.00 pp), and AsCast_Detail_Nital (+8.58 pp, predicted 0.00 pp) and AsCast_Overview_Nital (+5.17 pp, predicted 1.05 pp) on seed 2. At `bse_low`, accepted within / accepted outside / rejected within / rejected outside were 10/1/0/1 and 9/2/0/1, against 9/0/1/2 and 8/0/1/3 with the seed-0 risk models. The stage-1 model changed with each fit: as-cast fold `thr_sens+tta_spread`, `thr_sens+sdc`, `sdc+tta_spread` (inner seeds 0, 1, 2); Q980_9h_AC fold `boundary_len+sdc`, `sdc`, `uncertain_share+sdc`; Q980_0h_WC `sdc` each time (`results/e3*/table_e3.md`). Selection among 15 feature models on 8 calibration fields is not stable between trainings, and the as-cast fold calibrates on two heat-treated specimens whose cross-fitted errors are small. The BSE-only headline holds for one fit of the risk models, not for the fitting procedure.

**Other predictions that failed.** H3, H4 and H5 are not supported and H6 holds only in part (§2). Of the two kinds of fast-scan error (`results/e6_bands/table.md`), the seed-unstable ones lie away from label edges (H3 row of the scorecard; on seed 2 AsCast_Detail_Nital reads +8.58 pp, and the part within 0.38 µm, or 20 px, of a label edge is −1.82 pp, of the opposite sign). The stable under-calls sit near edges: AsCast_Detail_Vilella reads −4.62 / −4.66 / −2.85 pp on seeds 0 / 1 / 2, with 4.1 to 4.7 pp of under-call within 0.38 µm in every run; on seed 0 nearly all of the Q980_9h_AC Overview under-call lies within 2.08 µm of an edge, a band covering a third of the crop. The slow image alone (`bse_high`) is closer on both kinds (seed 2: Q980_9h_AC_Detail_Nital +0.34 pp, AsCast_Detail_Nital −0.22 pp; seed 0: AsCast_Detail_Vilella −4.62 → +0.28 pp, Q980_9h_AC_Overview_Vilella −3.58 → −1.21 pp; `results/e7/table_e7.md`). The mean signed `bse_low` error on seed 0 is −0.49 pp (`results/e2/table2.md`), so the positive bias that the preregistration expected from the 2 px ignore band does not show in the mean. Since not every field was within 2 pp (6 of 12 above 2 pp on seed 0), the preregistered simulated-noise test was not triggered.

Only the two as-cast Detail fields show a deep dark band at the label edge in the slow BSE image (dips of 158 and 105 grey levels, 0.42 and 0.23 µm wide, minimum just inside the carbide label); the heat-treated Detail fields show shallow, narrow dips (12–36 grey levels, at most 0.10 µm) or none (`results/boundary/dip_table.md`). One reading is an etch groove where a thin martensite rim next to the carbide is attacked; Nayak et al. (2020) describe that rim in this alloy. The as-cast labels count the band as carbide, and the as-cast models were trained on specimens where it is weak or absent, so the AsCast_Detail_Vilella under-call fits this reading; it does not prove it. The cause of the Q980_9h_AC Overview under-call is open.

**The BSE-only rule wasted some effort.** On seed 0 all three slow scans it requested were for fields already within 5 pp. On seeds 1 and 2 it abstained on Q980_9h_AC_Detail_Nital (predicted 7.28 and 6.71 pp) when the fused estimate was off by only 0.05 and 0.08 pp.

**The check is cautious in two folds and over-confident in one.** The inner models' cross-fitted `bse_low` errors are larger than the held-out errors in the Q980_0h_WC fold (8.33 against 1.06 pp) and the Q980_9h_AC fold (4.72 against 2.90 pp), and smaller in the as-cast fold (2.41 against 3.31 pp; `results/inner_check/summary.md`).

**Two trainings crashed.** `outer_Q980_0h_WC` seed 0 (17:12 EST, after step 3050) and `outer_AsCast` seed 2 (18:35, after step 650) stopped with a cuDNN host-memory allocation error (`logs/queue_errors.log`, `logs/queue_stdout.log`) and resumed from their last checkpoint (steps 3000 and 500; model, optimiser, schedule and random-number state restored). An `inner_AsCast` run started at 17:23 did not continue after the queue restart at 17:24 (step 200, no checkpoint yet); it was trained from step 0 at 17:27.

**Not done.** The optional signed-bias correction (§5 of the preregistration) was not evaluated. The fitted stop rule has not been run on the other-microscope images. Nothing was trained on the extra views (other microscopes, voltages, detectors) of the training specimens, although the challenge author confirmed on 15 Dec that this is allowed; every result here is the 48-image starter subset. The view-to-label offsets were measured but not corrected.

## 6. What existed before the event

- The U-Net training script and the idea of a learned reliability check (a small model that decides whether a piece of a segmentation can be trusted) come from Neal's earlier public nanowire project, `github.com/neal4146/nanowire-segmentation` (`pipeline/bakeoff/train_unet.py`). Settings inherited from it unchanged are marked "NW" in `PREREGISTRATION.md` §4. No nanowire data, labels or weights are used.
- ImageNet weights for the ResNet-34 encoder, through `segmentation_models_pytorch`.
- The challenge starter code (`src/reliable_sem/`, unchanged), its downloader and its baselines, and the HCCI SEM dataset.

**When each model was trained** (`logs/training_log.csv`; times EST; one NVIDIA GeForce RTX 4070 Laptop GPU, 4000 steps each). The 12 models of the primary analysis were trained on Mon 14 Dec 2026 between 16:50 and 19:08, the six D2 inner models on Tue 15 Dec between 01:07 and 02:21. Training on challenge data started the evening before the official start on Tue 15 Dec, by the team's decision. Before that, three 40-step timing runs were made and deleted; they produced no predictions.

| Model | Seed | Start | End | Wall time (min) | Training time (min) | Note |
|---|---|---|---|---|---|---|
| outer_AsCast | 0 | 16:50 | 17:03 | 12.86 | 12.86 | |
| outer_Q980_0h_WC | 0 | 17:03 | 17:27 | 23.75 | 10.94 | crashed 17:12 after step 3050; resumed from step 3000 at 17:24 |
| outer_Q980_9h_AC | 0 | 17:12 | 17:22 | 10.45 | 10.45 | |
| inner_AsCast | 0 | 17:27 | 17:38 | 10.66 | 10.66 | |
| inner_Q980_0h_WC | 0 | 17:38 | 17:49 | 10.42 | 10.42 | |
| inner_Q980_9h_AC | 0 | 17:49 | 18:00 | 10.49 | 10.49 | |
| outer_AsCast | 1 | 18:00 | 18:11 | 10.43 | 10.43 | |
| outer_Q980_0h_WC | 1 | 18:11 | 18:22 | 10.48 | 10.48 | |
| outer_Q980_9h_AC | 1 | 18:22 | 18:32 | 10.41 | 10.41 | |
| outer_AsCast | 2 | 18:33 | 19:07 | 34.38 | 10.83 | crashed 18:35 after step 650; resumed from step 500 at 18:58 |
| outer_Q980_0h_WC | 2 | 18:36 | 18:46 | 10.76 | 10.76 | |
| outer_Q980_9h_AC | 2 | 18:47 | 18:57 | 10.64 | 10.64 | |
| inner_AsCast | 1 | 01:07 | 01:21 | 14.25 | 14.25 | D2 (Tue 15 Dec) |
| inner_Q980_0h_WC | 1 | 01:22 | 01:36 | 14.03 | 14.03 | D2 |
| inner_Q980_9h_AC | 1 | 01:36 | 01:49 | 12.84 | 11.08 | D2; queue shell stopped at step 2050 (about 01:43) when the work moved to another working session; resumed from the step-2000 checkpoint |
| inner_AsCast | 2 | 01:49 | 02:00 | 10.50 | 10.50 | D2 |
| inner_Q980_0h_WC | 2 | 02:00 | 02:11 | 10.34 | 10.34 | D2 |
| inner_Q980_9h_AC | 2 | 02:11 | 02:21 | 10.34 | 10.34 | D2 |

"Outer" models train on the two specimens other than the one named and are tested on it. "Inner" models train on the named specimen only and give the cross-fitted predictions the check is fitted on.

**Files used.** All models were trained on the 48 starter images only (`data/selection.csv`; file IDs 231–240, 267–276, 303–312, 627–636, 663–672 and 699–708, of which the starter takes 8 each). A fold trains on the 32 images of two specimens and never sees the third on any view. The 189 other-microscope images (`results/other_sem/downloads.csv`) were used for testing only. Every ID, by field and view, is in `results/report_tables/tables.md`.

## 7. Assumptions

| Assumption | What it means for the results |
|---|---|
| Cost is the starter's proxy: dwell × crop pixels. Fast dwell is 0.3 µs (Nital fields) or 0.5 µs (Vilella), slow dwell 10 µs | Beam ratios are ratios of this proxy, not of measured time or dose: sum of `cost_charged` over sum of `cost_bse_low`. The "low-view units" of `results/e4*/table3.md`, a mean of per-field ratios, give larger numbers (27.67 for always slow, 9.33 for the BSE-only rule on seed 0) |
| The SE image is counted two ways: as its own scan (as the starter's `Replay` charges it), and free when the BSE image of the same dwell was taken, as if both detectors recorded one scan | The two conventions change only the SE rows. The logged chamber pressure of SE and BSE images at the same dwell differs in 10 of 12 regions, so they were probably separate scans, if that value is a snapshot taken at acquisition (`results/data_checks/scan_pressure_check.md`). The challenge author does not know whether they shared a scan and accepts both ways (15 Dec); the separate charge is the main number |
| The target is the fraction of the crop, not of the bulk alloy | One field is not the alloy; a bulk fraction needs many fields (ASTM E1245) |
| Labels are approximate: WEKA plus expert correction, drawn using both SE and BSE contrast | Moving every label boundary by 1 px changes the fraction by 0.14–0.59 pp on Detail fields and 0.83–1.70 pp on Overview fields (§9). Some views sit up to about 20 px off the label, which limits IoU. A gain from fusing SE and BSE may partly reflect how the labels were made |
| Tolerance is 5 pp (the starter's default, fixed in the preregistration) | "Wrong accept" means accepted with an error above 5 pp |
| Physical widths use the acquisition pixel size from the dataset metadata: 19.2 nm (Detail), 104 nm (Overview) | The dataset does not state the calibration of the registered frames; µm values in §2 and §5 depend on this |

## 8. Limits

- Three specimens and 12 fields. Each specimen's four fields are two Detail/Overview pairs, and each Detail field lies inside its Overview field (seen on inspection of the images; no file records this check), so the fields are not independent. We report counts and ranges, not significance tests.
- In the primary analysis the risk models were fitted once, on inner models of seed 0. Refitted per seed (D2, post hoc), the BSE-only rule accepted 1 and 2 fields outside 5 pp.
- Each fold picks its risk model among 16–28 candidates on 8 points; the selection score is optimistic, and only the held-out result counts. D2 shows the instability: the stage-1 choice changed between fits in two of three folds. Model selection and shrinkage are unreliable in samples this small (Riley et al. 2021).
- E9 removes the D2 wrong accepts by construction. E8 used a feature already seen to rank held-out error and still did not repair the fitted check. The E11 threshold was chosen on these 12 fields and tested only on other instruments imaging the same fields. Only new specimens can test any of them.
- A bias that the fast and slow BSE images share is invisible to the check. Both Q980_9h_AC Overview fields read 3.58–4.82 pp low from `bse_low`, and still 2.22–4.44 pp low when the slow scan is fused in (`results/e2/roi_results.csv`). They are accepted at the fast scan; they are inside 5 pp here, but a slightly larger bias of this kind would be a wrong accept.
- On two of the three other microscopes the fast-scan error is large (9.70 and 13.59 pp), and one image there is read as almost all carbide without a strong warning from the uncertainty features of one training; the spread over three trainings did flag it (E11). Same fields and labels, so a check of the instrument only, run after E1 had been seen.
- The labels were drawn using both detectors; cost is a proxy, not time or dose; the number is the fraction of one crop, not of the bulk alloy (§7).
- The primary models were trained on Mon 14 Dec in the evening, before the official start on Tue 15 Dec, by the team's decision (§6).

## 9. Data checks

Run before training (`results/data_checks/`). The reference fraction is the carbide share of the standard 1024 crop. "±1 px" is the change in that fraction when every label boundary moves out or in by one pixel. The shifts are estimated by cross-correlation of edge maps; a peak below about 0.3 means the estimate is unreliable, and the overlays in the same folder are the better guide.

| Field | Fast dwell (µs) | Reference fraction (%) | +1 px / −1 px (pp) | `bse_high` against `bse_low`: dy, dx (px); peak | `bse_low` against label: dy, dx (px); peak |
|---|---|---|---|---|---|
| AsCast_Detail_Nital | 0.3 | 62.05 | +0.45 / −0.59 | 2, 3; 0.908 | −1, −23; 0.308 |
| AsCast_Detail_Vilella | 0.5 | 45.81 | +0.47 / −0.55 | 0, 0; 0.945 | −4, −15; 0.192 |
| AsCast_Overview_Nital | 0.3 | 41.12 | +1.19 / −1.34 | −2, −6; 0.706 | 0, 3; 0.525 |
| AsCast_Overview_Vilella | 0.5 | 32.54 | +1.56 / −1.70 | 0, 1; 0.829 | −3, −1; 0.553 |
| Q980_0h_WC_Detail_Nital | 0.3 | 41.69 | +0.33 / −0.44 | 0, 0; 0.742 | 8, 6; 0.152 |
| Q980_0h_WC_Detail_Vilella | 0.5 | 40.00 | +0.33 / −0.44 | 0, 1; 0.883 | 8, 5; 0.124 |
| Q980_0h_WC_Overview_Nital | 0.3 | 21.83 | +1.04 / −1.14 | −15, −5; 0.338 | 10, 2; 0.125 |
| Q980_0h_WC_Overview_Vilella | 0.5 | 26.55 | +1.12 / −1.27 | −3, 0; 0.589 | 4, −5; 0.114 |
| Q980_9h_AC_Detail_Nital | 0.3 | 27.84 | +0.16 / −0.22 | −10, 6; 0.389 | 1, 5; 0.141 |
| Q980_9h_AC_Detail_Vilella | 0.5 | 19.32 | +0.14 / −0.20 | 0, 0; 0.859 | 3, −2; 0.148 |
| Q980_9h_AC_Overview_Nital | 0.3 | 20.86 | +0.83 / −0.92 | 6, −3; 0.306 | −1, 4; 0.139 |
| Q980_9h_AC_Overview_Vilella | 0.5 | 21.63 | +0.86 / −0.92 | 0, 1; 0.564 | 3, 2; 0.225 |

Sources: `regions.csv`, `registration.csv`, `label_alignment.csv`. The reference fractions run from 19.32 to 62.05 %, which is why predicting the training mean is 14.26 pp off.

## 10. Repository map and references

| Path | Content |
|---|---|
| `PREREGISTRATION.md` | Predictions H1–H6, fixed settings, deviations D1 and D2 |
| `requirements-entry.txt` | Pinned extra packages, installed after the starter's `pip install -e .[dev]` and torch |
| `logs/` | Preregistration hashes, training and queue logs, choices fixed before E3, E4, D2, E8, E9, E11, E12 and E14, held-out looks, proposed deviations (P1–P3) |
| `src/reliable_sem/` | Starter code, unchanged |
| `src/ours/` | `train.py`, `predict.py`, `queue.py` (GPU); `fuse.py`, `reliability.py`, `evaluate.py` (E1–E3), `policy.py` (E4), `phase_errors.py` (E6), `card.py` (field card), `measure.py` (one field, one command), `ensemble.py` (E8: average of several trainings) |
| `scripts/` | Data checks, boundary diagnostic, inner check, E6 bands, E7, figures (`fig_error_cost_raw.py`: raw beam), `e9_extrapolation_guard.py`, `e11_seed_spread_rule.py`, `e12_seed_agreement_rule.py`, `e14_training_thresholds.py`, `report_tables.py` (per-specimen tables, file IDs), `verify_e3_e4.py` (independent check, imports nothing from `src/ours`), other-microscope fetch and scoring, labelling tiles |
| `results/` | Tables and figures per experiment (guide: `results/README.md`); D2: `e3_seed*/`, `e4_seed*/`; E9: `e9_guard/`; E8: `e8_ensemble/`, `e8b_fixed/` and their `_pairs/`; E11: `e11_seed_spread_rule/`; E12: `e12_seed_agreement_rule/`; E14: `e14_training_thresholds/`; per-specimen tables and file IDs: `report_tables/`; check reports: `verify/`; cards: `cards/`; raw-beam figure: `e4_figures/`. Probability maps and weights are not stored |
| `tests/` | Starter tests and tests of `src/ours` |
| `tools/label_tiles/` | Offline page for a human labelling comparison; self-tested, but no labelling has been done |
| `VALENCY_LOG.md` | Literature searches and what each changed (Soft Dice Confidence came from one) |
| `notebooks/` | Starter notebook; `02_reproduce_results.ipynb` (re-runs E1–E6 from the cache and compares with `results/`) |

**References**

- Bachmann, Stiefel, Müller, Mücklich. HCCI SEM dataset v1. Zenodo, doi:10.5281/zenodo.21931379 (CC BY 4.0).
- Challenge starter code: `github.com/DL4EM/michack3-reliable-sem` (MIT).
- Pourasiabi, Gates (2022). Wear 498–499:204312, doi:10.1016/j.wear.2022.204312. Carbide fraction, hardness and abrasion life in high-chromium iron.
- Borges, Pacheco, Silva. Soft Dice Confidence. arXiv:2402.10665.
- Guitar, Nayak, Campo Schneider, Schmauch, Mücklich (2023). Sci Rep, doi:10.1038/s41598-023-36364-1. Secondary carbides after 980 °C in 26 wt% Cr iron (basis of H5).
- Wiengmoon, Pearce, Nusen, Chairuangsri (2021). Micron, doi:10.1016/j.micron.2021.103025. Secondary carbides on destabilisation.
- Nayak, Guitar, Mücklich (2020). Metals 10:30, `mdpi.com/2075-4701/10/1/30`. Martensite rim at the eutectic-carbide edge in as-cast 26 wt% Cr iron.
- Sánchez et al. (2012). Microsc. Microanal. 18:1355, doi:10.1017/S1431927612013566. BSE yield rises with mean atomic number; SE yield depends weakly on it.
- ASTM E1245-03(2023). Determining inclusion or second-phase content of metals by automatic image analysis (scope).
- Zenk et al. (2024). Comparative benchmarking of failure detection methods in medical image segmentation. arXiv:2406.03323.
- Riley et al. (2021). J Clin Epidemiol, doi:10.1016/j.jclinepi.2020.12.005. Shrinkage and selection are unreliable in small samples.
- Our earlier nanowire project: `github.com/neal4146/nanowire-segmentation`.
