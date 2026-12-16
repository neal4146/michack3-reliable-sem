# Know when to stop: carbide fraction from a fast SEM scan, and when another image is worth taking

*The original challenge README (setup, public data, data and code rights) is in [`CHALLENGE_README.md`](CHALLENGE_README.md).*

## 1. What this entry does

For each SEM field of high-chromium cast iron we measure the carbide area fraction from the fast backscattered-electron (BSE) scan, then accept it, take the slow scan, or abstain.

- **Segmenter.** On specimens it never saw, a U-Net reads the fast BSE image with a mean error of 3.09 pp over three trainings (2.43, 3.24, 3.60 pp). The best starter control is 14.26 pp.
- **Stop rule (E12, post hoc).** Train the U-Net three times. If the three fractions from the fast scan agree within τ pp (max − min), accept their mean. Otherwise take the slow BSE scan, fuse, and accept if the three fused fractions agree within τ. Otherwise abstain. Nothing is fitted.
- **Main result: the τ sweep.** On these 12 fields, no field more than 5 pp off was accepted at any τ from 1.0 to 4.0 pp. At τ = 2.5 pp: 12 of 12 accepted, error 1.97 pp, 7.25 × the beam of the fast scan (3 slow scans). Always scanning slowly costs 26 × and gives 1.44 pp.
- **How close the zero is.** The largest error among accepted fields is 4.69 pp (τ = 2.5 pp), so the zero holds by 0.31 pp, under 1 pp. On the inner folds the same rule makes 2 wrong accepts at every τ, from an error that all three trainings share.
- **Other microscopes.** 35 fast BSE images of the same fields from three other SEMs: no wrong accept up to τ = 3.0 pp (largest accepted error 4.94 pp), 2 at 3.5 and 3 at 4.0.
- **Not pre-specified.** The per-field errors had been seen before 2.5 pp was written down, and E12 came after the preregistered rule failed (§7). τ = 2.5 pp is one point on the sweep.
- **How we got here.** The preregistered rule fitted an error model on 8 fields. It failed in its own order (2 and 3 wrong accepts in two of three runs) and, without SE, when refitted (D2). §3.

Three specimens, 12 fields: nothing beyond this dataset is shown.

## 2. Results

Leave one specimen out, three times. **Error**: mean absolute error of the fraction in pp, over fields within a specimen, then over specimens (the starter's `summarize()`); abstained fields are scored at the estimate the rule had when it stopped. **Wrong accept**: accepted, more than 5 pp off. **Beam**: cost of the images taken over that of the fast BSE images (dwell × pixels); a slow scan costs 33 fast scans on Nital fields, 20 on Vilella fields. E12 numbers: `results/e12_seed_agreement_rule/summary.md`, recomputed independently in `verify.md` there (match).

### 2.1 The τ sweep on the 12 held-out fields (main result)

| τ (pp) | Wrong accepts | Largest accepted error (pp) | Accepted | Error, all (pp) | Beam (× fast) | Slow scans | Accepted fast / after slow / abstained |
|---|---|---|---|---|---|---|---|
| 1.0, 1.5 | 0/12 | 4.69 | 9/12 | 1.75 | 9.33 | 4 | 8 / 1 / 3 |
| 2.0 | 0/12 | 4.69 | 11/12 | 1.97 | 7.25 | 3 | 9 / 2 / 1 |
| **2.5** | 0/12 | 4.69 | 12/12 | 1.97 | 7.25 | 3 | 9 / 3 / 0 |
| 3.0, 3.5, 4.0 | 0/12 | 4.69 | 12/12 | 1.97 | 7.25 | 3 | 9 / 3 / 0 |

The largest accepted error is 4.69 pp at every τ: the zero holds by 0.31 pp, and the inner folds show 2 wrong accepts from shared error (§2.2). Three accepted fields are 3–5 pp off, all at the fast scan: Q980_9h_AC_Overview_Nital −4.69 pp, Q980_9h_AC_Overview_Vilella −4.00 pp, and from τ = 2.0 AsCast_Detail_Vilella −4.04 pp, with seed ranges of 0.26, 0.75 and 1.81 pp. This is the shared-error floor: the rule cannot see an error that all trainings make.

| Policy, same 12 fields | Wrong accepts | Accepted | Error, all (pp) | Beam (× fast) | Slow scans |
|---|---|---|---|---|---|
| **E12, τ = 2.5 pp** | 0/12 | 12/12 | 1.97 | 7.25 | 3 |
| Same slow scans per specimen, random fields (24 assignments) | 1.25 of 12 on average (0 to 2) | 12/12 | 2.44 (1.81 to 2.85) | 7.25 | 3 |
| Always fast BSE, mean of three trainings (seeds 0 / 1 / 2) | 2/12 (0, 2, 3) | 12/12 | 3.00 (2.43 / 3.24 / 3.60) | 1.00 | 0 |
| Always slow BSE, fused, mean of three trainings (seeds 0 / 1 / 2) | 0/12 (0, 0, 0) | 12/12 | 1.44 (1.47 / 1.58 / 1.53) | 26.00 | 12 |
| Starter: training mean, no image read | 12/12 | 12/12 | 14.26 | n/a | 0 |

Of the 24 random assignments, 3 do at least as well as E12 (`results/report_tables/tables.md`). The three models read the same images: beam is not tripled, inference is.

Per field, τ = 2.5 pp (pp; error = estimate − label):

| Field | Fast range | Fast error | Decision | Fused range | Final error |
|---|---|---|---|---|---|
| AsCast_Detail_Nital | 4.32 | +6.26 | slow scan, accept | 2.27 | +1.69 |
| AsCast_Detail_Vilella | 1.81 | −4.04 | accept fast | | −4.04 |
| AsCast_Overview_Nital | 6.83 | +1.97 | slow scan, accept | 1.64 | −1.20 |
| AsCast_Overview_Vilella | 0.33 | +2.66 | accept fast | | +2.66 |
| Q980_0h_WC_Detail_Nital | 0.79 | +1.03 | accept fast | | +1.03 |
| Q980_0h_WC_Detail_Vilella | 0.26 | +0.30 | accept fast | | +0.30 |
| Q980_0h_WC_Overview_Nital | 0.65 | +1.95 | accept fast | | +1.95 |
| Q980_0h_WC_Overview_Vilella | 0.26 | +1.52 | accept fast | | +1.52 |
| Q980_9h_AC_Detail_Nital | 6.43 | −7.11 | slow scan, accept | 0.23 | +0.14 |
| Q980_9h_AC_Detail_Vilella | 0.03 | +0.42 | accept fast | | +0.42 |
| Q980_9h_AC_Overview_Nital | 0.26 | −4.69 | accept fast | | −4.69 |
| Q980_9h_AC_Overview_Vilella | 0.75 | −4.00 | accept fast | | −4.00 |

Both fast-scan failures had ranges above 4 pp and were within 1.7 pp after the slow scan.

Per specimen (error in pp; wrong accepts of 4; slow scans of 4; seeds 0, 1, 2 where they differ). All rules, with wrong-stop rates: `results/report_tables/tables.md`.

| Policy | AsCast | Q980_0h_WC | Q980_9h_AC |
|---|---|---|---|
| **E12, τ = 2.5 pp** | 2.40; 0; 2 | 1.20; 0; 0 | 2.31; 0; 1 |
| Always fast BSE | 3.31, 3.87, 4.85; 0, 1, 2; 0 | 1.06, 1.30, 1.25; 0; 0 | 2.90, 4.55, 4.71; 0, 1, 1; 0 |
| Always slow | 1.79, 1.84, 1.67; 0; 4 | 0.92, 1.03, 1.07; 0; 4 | 1.71, 1.88, 1.85; 0; 4 |
| Preregistered rule | 3.37, 7.81, 7.81; 0, 2, 2; 0 | 1.06, 1.30, 1.25; 0; 0 | 2.16, 2.45, 4.21; 0, 0, 1; 1 |
| D2 (seeds 1, 2) | 3.87, 4.85; 1, 2; 0 | 1.30, 1.25; 0; 0 | 2.38, 2.36; 0; 1 |

### 2.2 Other microscopes, inner folds, thresholds from training specimens

Checks, not clean tests: E11's seed spreads on these images and rows had been seen (§7).

**Other microscopes** (extension P2, no retraining): the same 12 fields on three other SEMs, 35 fast BSE images (Helios G4 PFIB 12, Zeiss Gemini 12, VEGA3 11), each with a slow BSE image of the same field on the same instrument. Plain mean over images.

| τ (pp) | Wrong accepts | Largest accepted error (pp) | Accepted | Error, all (pp) | Error, accepted (pp) | Beam (× fast) | Slow scans |
|---|---|---|---|---|---|---|---|
| 1.0 | 0/35 | 4.94 | 19/35 | 5.12 | 1.87 | 8.67 | 20 |
| 1.5 | 0/35 | 4.94 | 21/35 | 5.12 | 2.01 | 7.89 | 18 |
| 2.0 | 0/35 | 4.94 | 24/35 | 5.14 | 2.09 | 7.55 | 17 |
| **2.5** | 0/35 | 4.94 | 27/35 | 5.13 | 2.03 | 7.21 | 16 |
| 3.0 | 0/35 | 4.94 | 27/35 | 5.19 | 2.10 | 6.88 | 15 |
| 3.5 | 2/35 | 7.73 | 29/35 | 5.18 | 2.39 | 6.54 | 14 |
| 4.0 | 3/35 | 7.73 | 29/35 | 5.24 | 2.46 | 5.86 | 12 |

At 2.5 pp, 10 of the 35 fast images are more than 5 pp off: 7 abstained, 3 were accepted after the slow scan within 5 pp. The largest accepted error, 4.94 pp (VEGA3, Q980_9h_AC_Overview_Nital, after the slow scan), is the same shared under-call, 0.06 pp inside the tolerance.

**Inner folds.** 24 rows: each training specimen's fields read by the inner models trained on the other one. 2 wrong accepts at every τ up to 3.0 pp, 3 from 3.5. The two are the Q980_9h_AC Overview fields read by the models trained on Q980_0h_WC: −5.26 and −5.36 pp, accepted at the fast scan with ranges 0.73 and 0.46 pp.

**Thresholds from the training specimens only** (E14, post hoc, asked for by the challenge author). Fast BSE only, accept or abstain; each fold's threshold is read off its 8 cross-fitted training fields. "Training-safe" is the loosest threshold with no wrong accept among them (`results/e14_training_thresholds/table.md`).

![Error and wrong accepts against accepted fields](results/e14_training_thresholds/figure_e14.png)

| Score | Accepted at training-safe | Wrong accepts | Error, accepted (pp) |
|---|---|---|---|
| Primary risk models, seeds 0, 1, 2 | 4/12, 3/12, 3/12 | 0, 0, 0 | 2.72, 1.15, 0.87 |
| Refitted per seed (D2), seeds 1, 2 | 11/12, 8/12 | 1, 2 | 2.77, 3.05 |
| Range of the three trainings | 7/12 | 0 | 2.12 |

The refitted check makes at least 1 wrong accept at every threshold; the range makes none up to 8 of 12 accepted.

### 2.3 Preregistered hypotheses

| | Prediction (`PREREGISTRATION.md` §3) | Verdict | Deciding numbers (seeds 0 / 1 / 2) |
|---|---|---|---|
| H1 | U-Net on the fast BSE image beats 14.26 pp; target 5 pp | Held | 2.43 / 3.24 / 3.60 pp |
| H2 | Fast SE beats slow BSE per unit cost | Not supported | + fast SE 1.48 / 3.20 / 4.33 pp; + slow BSE 1.47 / 1.58 / 1.53 pp |
| H3 | The slow scan helps only with noise at phase edges | Not supported | rank correlation −0.446 (36 field-runs), not positive |
| H4 | Detector disagreement predicts error better than the starter's features | Not supported | 6.28 against 6.63 pp; a constant 4.68 pp (seed 0) |
| H5 | False carbide in heat-treated specimens lies on secondary carbides | Not supported where testable | 0.4 % and 0.0 % of false carbide, against 6.1 % and 13.2 % of the area |
| H6 | As-cast worst, Q980_0h_WC middle, Q980_9h_AC best | Partly | as-cast worst on seeds 0 and 2; Q980_0h_WC easiest on every seed |

Files: `results/e10/`, `e2/`, `e7/`, `e3/`, `e6/`, `e1/`. IoU of the fast BSE mask is 0.851 (seed 0), limited by view-to-label offsets of up to about 20 px that the challenge author confirmed are in the source data; so we lead with the fraction error.

### 2.4 E15 (post hoc): trained with extra images

> **An add-on, not a replacement.** Everything above is trained on the 48 starter images only. It stays the headline and is the starter-only comparison the challenge author asked for.
>
> On 15 Dec the challenge author allowed extra images from the full dataset, as long as every view of the held-out specimen stays out of training and tuning. E15 retrains the nine outer models with the same settings and adds the Helios G4 PFIB and Zeiss Gemini images (BSE and SE, 10 kV, fast and slow) of each fold's two training specimens. That is 64, 62 and 62 images per fold (94 in all), and they make up half of every batch. No view of the held-out specimen, no VEGA3 image and no InLens image was used. The code refuses a held-out view when it builds the list, when it loads an image and before it predicts. The choices were written before training (`logs/e15_choices_before_run.md`), and the list of images is in `results/e15_extra_images/extra_images.csv`.
>
> | Same 12 held-out fields | Starter-only | E15 |
> |---|---|---|
> | Fast BSE error, seeds 0 / 1 / 2 (pp) | 3.09 (2.43 / 3.24 / 3.60) | 2.13 (2.41 / 2.13 / 1.85) |
> | Slow BSE error, mean of three (pp) | 1.18 | 1.54 |
> | E12 at τ = 2.5 pp: wrong accepts | 0/12 | 0/12 |
> | E12: accepted | 12/12 | 11/12 |
> | E12: error, all fields (pp) | 1.97 | 1.78 |
> | E12: beam (× fast) and slow scans | 7.25, 3 | 3.08, 1 |
> | E12: largest accepted error (pp) | 4.69 | 4.66 |
>
> The E15 rule makes no wrong accept on the 12 fields at any τ from 1.0 to 4.0 pp. Two fields that needed the slow scan before now agree at the fast scan: AsCast_Overview_Nital (range 6.83 → 1.09 pp, error −1.98 pp) and Q980_9h_AC_Detail_Nital (6.43 → 0.58 pp, +0.09 pp). AsCast_Detail_Nital disagrees more (10.42 pp) and is abstained after the slow scan, although its fused error is +0.53 pp. The three near misses are the same fields as before (−4.23, −4.66 and −3.21 pp), so the shared-error floor is still there.
>
> **Other microscopes** (35 fast BSE images, τ = 2.5 pp, starter-only → E15). All 35: wrong accepts 0 → 2, accepted 27 → 32, error 5.13 → 3.55 pp. Both wrong accepts are Q980_9h_AC_Overview_Vilella, accepted at the fast scan: VEGA3 −7.90 pp and Zeiss −7.26 pp. They are there at every τ. **VEGA3**, the only instrument E15 never saw (11 images): 0 → 1 wrong accept, 8 → 9 accepted, error 10.57 → 6.51 pp. **PFIB and Zeiss** (24 images) are now instruments the models were trained on, so these rows test only a new specimen: 0 → 1 wrong accept, 19 → 23 accepted, 2.64 → 2.20 pp.
>
> The extra images make the fast BSE read better and cut the slow scans. On the other microscopes they also make the three trainings agree on an error they share, and the rule cannot catch that. Slow-scan single-view errors got worse (slow BSE 1.18 → 1.54 pp, slow SE 2.19 → 3.03 pp). The evaluation code reproduces the starter-only fractions exactly on a starter-only model, and a separate pandas script recomputes the E12 headline (match). Details: `results/e15_extra_images/summary.md`.

## 3. How we got to E12

BSE-only order, budget B100 unless stated; seeds 0, 1, 2, or one value for rules that use all three trainings.

| Step | Rule | Fixed | Wrong / all | Wrong / accepted | Error (pp) | Beam (× fast) |
|---|---|---|---|---|---|---|
| Preregistered | fitted check; fast BSE → fast SE → slow BSE → abstain | before training | 0/12, 2/12, 3/12 | 0/12, 2/12, 3/12 | 2.20, 3.85, 4.42 | 3.27, 3.27, 3.38 (3.08 on every seed if SE is free) |
| D1 | fitted check (inner seed 0); fast BSE → slow BSE → abstain | after single-view and fusion results | 0/12, 0/12, 0/12 | 0/12, 0/11, 0/11 | 1.86, 2.13, 1.83 | 7.25, 7.25, 9.33 |
| D2 | D1 refitted per seed (seeds 1, 2) | before the new inner models were trained | 1/12, 2/12 | 1/12, 2/12 | 2.51, 2.82 | 3.08, 3.08 |
| E8 | fitted check on the average of three trainings | before D2 ran | 1/12 | 1/12 | 2.44 | 3.08 |
| E9 | D1 and D2 with an extrapolation guard | after D2 | 0/12, 0/12, 0/12 (by construction) | 0/11, 0/9, 0/9 | 1.85, 2.10, 1.92 | 9.33, 11.42, 9.33 |
| E11 | three trainings, standard deviation ≤ 1.0 pp | after the main-field spreads | 0/12 | 0/9 | 2.05 | 7.25 |
| E12 | three trainings, range ≤ 2.5 pp at both steps | after all of the above | 0/12 (largest accepted error 4.69 pp; inner folds: 2 wrong) | 0/12 | 1.97 | 7.25 |

**The preregistered rule** (`src/ours/reliability.py`, `policy.py`; chosen models in `results/e3/table_e3.md`). A ridge regression on at most two image-only features, chosen and fitted on 8 cross-fitted fields of the two training specimens, predicts the error; accept if at most 5 pp. The preregistered order takes the fast SE image next. On seeds 1 and 2 it accepted four BSE + SE fusions on the as-cast Nital fields at +6.16 to +19.61 pp (predicted 1.10–1.43 pp) and one three-view fusion at −7.50 pp. SE misreads the as-cast specimen: AsCast_Overview_Nital reads +18.6, +33.5 and +34.1 pp from `se_low` alone (seed 0: 88 % of the false carbide is austenite), and that fold's check, fitted on two heat-treated specimens, had not seen this.

**D1 and D2.** Without SE (D1), the check fitted once on inner models of seed 0 accepted no field outside 5 pp in three runs. Refitted per seed (D2), it accepted at the fast scan AsCast_Detail_Nital on seed 1 (+5.95 pp, predicted 0.00 pp), and AsCast_Detail_Nital (+8.58 pp, predicted 0.00) and AsCast_Overview_Nital (+5.17 pp, predicted 1.05) on seed 2. The chosen features changed with each fit in two of three folds (as-cast: `thr_sens+tta_spread`, `thr_sens+sdc`, `sdc+tta_spread`). Choosing among 15 models on 8 fields is not stable; D1 held for one fit, not for the method.

**E8 and E9.** The average of three trainings (E8) read the fast image at 2.94 pp, with 2 fields outside 5 pp; the fitted check still accepted one (AsCast_Detail_Nital, +6.51 pp), because the as-cast fold's worst calibration fields had small seed spreads. An extrapolation guard (E9) removed the D2 wrong accepts, but it was designed after seeing them.

**E11 and E12.** What held up fits nothing: disagreement between the three trainings. E11 (standard deviation ≤ 1.0 pp) abstained on the 3 fields that needed a slow scan, although their fused errors were 0.14–1.98 pp. E12 uses the range, repeats the test after the slow scan, and is swept from 1 to 4 pp. Choices written on 15 Dec at 12:00 EST, run once at 12:05 EST (`logs/e12_choices_before_run.md`).

**Confident errors** (cards in `results/cards/`):

| Field | Rule | Read | Label | Error (pp) | Signal at the time |
|---|---|---|---|---|---|
| AsCast_Detail_Nital, seed 2 | D2, fast BSE | 70.6 % | 62.0 % | +8.58 | Predicted error 0.00 pp (`confident_errors/d2_AsCast_Detail_Nital_seed2.png`; seed 1: +5.95 pp, also 0.00) |
| AsCast_Overview_Nital, seed 2 | Preregistered, fast BSE + fast SE | 60.7 % | 41.1 % | +19.61 | Predicted error 1.37 pp (`preregistered/seed2/AsCast_Overview_Nital.png`) |
| Q980_9h_AC_Overview_Vilella, Zeiss, slow BSE | E11 | 15.7 % | 21.6 % | −5.88 | Trainings agree within 0.16 pp (standard deviation) |

## 4. Method

1. **Segment.** One U-Net (ResNet-34 encoder, ImageNet weights, `segmentation_models_pytorch` 0.6.0) per held-out specimen and seed, trained on all four views of the full frames of the two training specimens: 4000 steps, batch 8, 512 px patches, BCE + soft Dice, pixels within 2 px of a label edge left out of the loss. At test time the 1024 × 1024 crop is z-scored, the output is averaged over 8 flips and rotations, and the fraction is the share of pixels with p > 0.5 (`PREREGISTRATION.md` §4).
2. **Fuse.** The slow-scan probability map is aligned to the fast one by cross-correlation (integer shift, ±32 px) and the maps are averaged; if the peak is below 0.3, the two fractions are averaged. No label is used.
3. **Decide (E12)**, from the three trainings of the field's fold (seeds 0, 1, 2):
   1. Fast BSE: estimate = mean of the three fractions. If their range (max − min) is ≤ τ, accept.
   2. Otherwise take the slow BSE scan and fuse it per seed. If the range of the three fused fractions is ≤ τ, accept their mean.
   3. Otherwise abstain.

   No label and no fitted number; only the images already taken for that field. A slow-scanned field pays for both scans.

## 5. How to run

From the repository root; on Windows use `.venv\Scripts\python.exe` for `python`. Training and prediction need a GPU; the experiments run on a CPU from cached probability maps.

```
python -m venv .venv
python -m pip install -r requirements.txt          # the starter package, incl. src/ours
python -m pip install torch==2.14.1 torchvision==0.29.1 --index-url https://download.pytorch.org/whl/cu126
python -m pip install -r requirements-entry.txt    # other extra packages, pinned
python scripts/download_data.py                                                         # 12 fields x 4 views
python scripts/download_data.py --prepare-only --crop 0 --output data/processed_full    # full frames, for training
python -m ours.queue --stages outer0 inner0 outer12    # GPU: the 12 primary models and their cached maps
python -I scripts/other_sem_fetch.py                   # other microscopes: 378 single files by HTTP range
python -I scripts/other_sem_eval.py                    # GPU: scores them, writes cache/other_sem/ (E12 needs it)
python scripts/e12_seed_agreement_rule.py              # E12 -> results/e12_seed_agreement_rule/
python scripts/e12_verify.py                           # independent check of the 12-field numbers
python scripts/report_tables.py                        # per-specimen tables, random controls, file IDs
python -m pytest                                       # tests; those needing torch, OpenCV or data skip without them
```

[TODO: a release of the trained weights or the cache, so that the CPU steps can run without training.]

E12 also needs the E3 and D2 results for seeds 0–2 (in `results/`; to rebuild them, train the D2 inner models first). Every other command (baselines, E1–E11, D2, E13, E14, figures) is in [`REPRODUCE.md`](REPRODUCE.md). `scripts/verify_e3_e4.py` re-derives E3 and E4 without importing `src/ours` (0 mismatches). `notebooks/02_reproduce_results.ipynb` re-runs E1–E6 from the cache (8 of 8 PASS when saved).

**One field.** `python -m ours.measure --roi AsCast_Detail_Nital --seed 1 --from-cache` prints each step's fraction and writes a card. Its decision is the older fitted rule (D1); for E12, run seeds 0, 1 and 2 and compare the fractions. AsCast_Detail_Nital: fast 66.3, 68.0 and 70.6 % (range 4.32 pp, above 2.5: slow scan); fused 62.6, 63.8 and 64.8 % (range 2.27 pp: accept 63.7 %; label 62.05 %).

## 6. Dwell test (E13, post hoc): validation failed, no dwell curve

E13 tried to separate dwell from etchant by adding simulated noise to the slow scans (`logs/e13_dwell_choices_before_run.md`). It had to reproduce the real fast scans of the training specimens first, and it did not: the simulated scans moved the fraction by a median 1.50 pp, above the limit set in advance, the median real seed range of 1.46 pp (Nital 3.95 pp, Vilella 0.51 pp). So no held-out field was simulated. The real fast-scan noise is correlated along and across scan lines, follows no common variance law across fields, and does not scale as 1/dwell between the Nital and Vilella sessions, which used different working distances (`results/e13_dwell/summary.md`). Dwell and etchant stay confounded.

## 7. Honest accounting

**Preregistration.** `PREREGISTRATION.md` was written on Mon 14 Dec at 16:46 EST, before any model was trained; its SHA-256 was recorded at 16:49:48 EST (`logs/prereg_sha256.txt`), it was committed as `dbf4c5f` at 16:55, and E1 ran at 17:28. Only its Deviations section has changed since. Before the settings were fixed, images and masks of all three specimens were inspected for the data checks; nothing was fitted to them.

**Public times.** First push 15 Dec 00:57:44 EST, after E1–E4. The pre-run notes of D2, E8, E9 and E11 were pushed at 11:36 EST, after those runs. The E12 note was committed at 11:59 EST, before the run, and pushed with the results at 14:54 EST. The E13 and E14 notes were first pushed at 15:26:44 EST, after both runs (E14 at 15:11, E13 at 15:18–15:20). Before a push, times rest on local records.

**Deviations.** D1 and D2 are in `PREREGISTRATION.md`; P2 and P3 (E8) are proposals in `logs/proposed_deviations.md`; E9 and E11–E15 are post hoc, each with a note written before its run.

**What had been seen before E12** (`logs/e12_choices_before_run.md`): the per-field, per-seed errors (printed 14 Dec 19:34 EST; seed ranges can be read off them); E3–E11, including E11's seed spreads on all three data sets; a local research note (14 Dec, 23:47 EST) that named 2.5 pp "for example"; a print of the per-seed estimates at about 11:55 EST on 15 Dec. So τ = 2.5 pp is not pre-specified, and on these 12 fields E12 is a description, not a test.

**Every look at held-out results**, with its time, is listed in [`logs/held_out_looks_timeline.md`](logs/held_out_looks_timeline.md). The one that matters most here: on 14 Dec at 19:34 EST a review command found that the seed spread ranks the fast-scan error (rank correlation 0.63), before E3 was designed.

**What went wrong.**
- **Two kinds of fast-scan error** (`results/e6_bands/table.md`, `results/e7/table_e7.md`). Errors that change between trainings lie away from label edges; the slow scan removes them, and E12 catches them. Stable under-calls sit near label edges (AsCast_Detail_Vilella, both Q980_9h_AC Overviews); all trainings make them, so E12 accepts them.
- Only the as-cast Detail fields show a deep dark band at the label edge in the slow BSE image (dips of 158 and 105 grey levels; `results/boundary/dip_table.md`). An etch groove would fit the AsCast_Detail_Vilella under-call but is not proven. The cause of the Q980_9h_AC Overview under-call is open.
- **The three fields that needed a slow scan are all Nital fields** (0.3 µs): fast ranges 4.32, 6.43 and 6.83 pp. The largest range among the six Vilella fields (0.5 µs) is 1.81 pp. Dwell and etchant are confounded here.
- Two trainings crashed and resumed (`logs/queue_errors.log`).
- Not done: the optional signed-bias correction; the fitted rule on the other microscopes; E12 in the one-field tool; correcting the view-to-label offsets. Training with extra images of the training specimens, which the challenge author confirmed on 15 Dec is allowed, was done afterwards as E15 (§2.4, post hoc).

## 8. What existed before the event, and the files used

- The U-Net training script and the idea of a learned reliability check come from Neal's earlier public nanowire project, `github.com/neal4146/nanowire-segmentation`; inherited settings are marked "NW" in `PREREGISTRATION.md` §4. No nanowire data, labels or weights are used.
- ImageNet encoder weights; the starter code (`src/reliable_sem/`, unchanged) and baselines; the HCCI SEM dataset.

The 12 primary models were trained on Mon 14 Dec, 16:50–19:08 EST, the evening before the official start, by the team's decision; the six D2 inner models on 15 Dec, 01:07–02:21 EST (`logs/training_log.csv`); the nine E15 models on 15 Dec, 15:47–17:45 EST (`logs/e15_training_log.csv`).

All models except the nine E15 models were trained on the 48 starter images only (`data/selection.csv`; file IDs 231–240, 267–276, 303–312, 627–636, 663–672 and 699–708, of which the starter takes 8 each). A fold trains on 32 images of two specimens and never sees the third. The 189 other-microscope images (`results/other_sem/downloads.csv`) were used for testing only, except in E15, whose folds also trained on the 62–64 PFIB and Zeiss BSE/SE images of their two training specimens (`results/e15_extra_images/extra_images.csv`). Every ID by field and view: `results/report_tables/tables.md`.

## 9. Assumptions and limits

| Assumption | What it means |
|---|---|
| Cost is the starter's proxy, dwell × pixels (fast 0.3 or 0.5 µs, slow 10 µs) | Beam ratios are not ratios of time or dose |
| An SE image is charged as its own scan (§3 also gives the cost if SE is free) | SE and BSE chamber pressures differ in 10 of 12 regions (`results/data_checks/scan_pressure_check.md`); the challenge author accepts both conventions. E12 uses no SE |
| The target is the fraction of one 1024 crop | Not the bulk alloy (ASTM E1245) |
| Labels are approximate | Moving every label edge by 1 px changes the fraction by 0.14–0.59 pp (Detail) and 0.83–1.70 pp (Overview) (`results/data_checks/regions.csv`) |
| Tolerance 5 pp, fixed in the preregistration | "Wrong accept" means accepted more than 5 pp off |

Limits stated by the challenge author, which apply here: only three specimens and 12 annotations; masks are approximate and drawn with both detectors, which may favour one; cost is a proxy, not time or dose; the pixel calibration of the registered frames is not given; whether SE and BSE were recorded in one scan is unknown.

Our own limits:
- Each Detail field lies inside its Overview field, so the 12 fields are not independent. We report counts, not significance tests.
- E12 came after every result above. The other-microscope images show the same fields and labels. Only a new specimen can test it.
- **Shared-error floor.** E12 cannot see an error that all three trainings share. On these 12 fields such errors reach 4.69 pp; on the inner folds 5.26 and 5.36 pp, which are wrong accepts.

## 10. Repository map and references

`PREREGISTRATION.md`; `REPRODUCE.md` (every command); `logs/` (hashes, training logs, choices before each experiment, held-out looks); `src/reliable_sem/` (starter, unchanged); `src/ours/` (our code); `scripts/`; `results/` (guide: `results/README.md`); `tests/`; `VALENCY_LOG.md` (literature searches and what each changed); `notebooks/`.

- Bachmann, Stiefel, Müller, Mücklich. HCCI SEM dataset v1. Zenodo, doi:10.5281/zenodo.21931379 (CC BY 4.0).
- Challenge starter code: `github.com/DL4EM/michack3-reliable-sem` (MIT).
- Borges, Pacheco, Silva. Soft Dice Confidence. arXiv:2402.10665.
- Guitar, Nayak, Campo Schneider, Schmauch, Mücklich (2023). Sci Rep, doi:10.1038/s41598-023-36364-1 (basis of H5).
- ASTM E1245-03(2023). Inclusion or second-phase content of metals by automatic image analysis.
