# Know when to stop: is the fast SEM scan enough?

**Three trained models read the same fast backscattered-electron (BSE) scan. If they agree, accept the reading; if not, scan slowly. This simple rule accepted no reading more than 5 points off, on specimens the models never saw and on three other microscopes. We also show where it is blind: when all three models miss the same thing.**

![Spread of the three models against the error of the fast reading, for 12 held-out fields and 35 fast scans from other microscopes, with beam cost](results/figures/headline_v2.png)

| | (a) 12 fields, held-out specimens | (b) Same fields, 3 other microscopes |
|---|---|---|
| Fast scans more than 5 points off | 2 of 12 | 10 of 35 |
| Of those, accepted from the fast scan | 0 | 0 |
| Answered | 12 of 12 | 27 of 35 (8 no answer) |
| Answers more than 5 points off | 0 | 0 |
| Mean error of the answers (points) | 1.97 | 2.03 |
| Beam, × the fast scans | 7.25 (always slow: 26) | 7.21 (always slow: 14) |

*Points* are percentage points of carbide area fraction. *Beam* is dwell time × pixels, the challenge's cost proxy, not measured time or electron dose.

**Run it** (setup in [`REPRODUCE.md`](REPRODUCE.md)):

```
python -m ours.measure --roi AsCast_Detail_Nital --from-cache                  # the rule on one dataset field
python -m ours.measure bse_low.png [--high bse_high.png] --fold outer_AsCast   # your own image files
```

It prints each step and the decision, and logs the beam used. If the slow scan is needed and not supplied, the answer is `REQUEST bse_high`. The old fitted check is kept as `--rule fitted`. [TODO: release the trained weights; a fresh clone cannot run the tool without them.]

## 1. The question

The carbide fraction of high-chromium cast iron governs its wear resistance and is measured from SEM images. In BSE the Cr-rich M7C3 carbide is darker than the Fe-rich matrix (lower mean atomic number). A slow scan (10 µs per pixel) costs 20 to 33 times the beam of a fast one (0.3 or 0.5 µs); the fast scan collects that many times fewer electrons per pixel, and its noise at carbide edges moves the fraction. **When is the fast scan enough, on metal the model never saw?**

What the microscope shows decides the answer:
- **Dwell and etch.** The three fields that needed a slow scan were all Nital-etched and scanned at 0.3 µs; no Vilella field (0.5 µs) did. Here dwell and etchant cannot be separated.
- **Detector.** The secondary-electron image follows surface relief and etch, not composition: in an as-cast field, 88 % of its false carbide lay on austenite. We use BSE only.
- **Heat treatment and etch.** After 9 h at 980 °C the carbides have a lighter shell (section 4); in the as-cast close-ups a dark band 0.2 to 0.4 µm wide lines them (section 5).

Data: the public HCCI dataset, three specimens (as cast; 980 °C for 0 h; 980 °C for 9 h) with four fields each (close-up "Detail" and "Overview", Nital or Vilella etch). We train on two specimens and test on the third, three times.

## 2. The rule

One U-Net, trained three times on the two training specimens, gives three models that read the same fast BSE image.
1. If their fractions agree within 2.5 points (largest minus smallest), accept the mean.
2. Otherwise take the slow scan, combine it with the fast one, and ask again.
3. If they still disagree, give no answer; a person then marks 100 dots (section 8).

Nothing is fitted and no label is used. The rule works from short exposures and decides the microscope's next step for each field. Three models triple the computing, not the beam. Three papers found through Valency changed what we did ([table](#papers-that-changed-what-we-did)).

## 3. Results

**(a) 12 held-out fields** ([summary](results/e12_seed_agreement_rule/summary.md)). No wrong accept and a mean error of 1.97 points, at 28 % of the beam of always scanning slowly (7.25 × against 26 ×; always slow: 1.44 points).

![Error against beam on the 12 held-out fields for the rule and the four controls, with coverage](results/figures/error_cost_coverage.png)

The training mean is 14.26 points off. Random slow scans at the same beam give 1.81 to 2.85 points over all 24 ways, with 0 to 2 wrong; 3 of the 24 do as well as the rule.

**(b) Three other microscopes** (Helios G4 PFIB, Zeiss Gemini, VEGA3; 35 fast scans, no retraining). None of the 10 bad fast scans was accepted from the fast scan: 7 got no answer, 3 were accepted after the slow scan within 5 points. All 27 answers were within 5 points, at 7.21 × this set's fast beam (always slow: 14 ×, 6 of 35 wrong).

**What the zero means.** (b) is the same fields and labels, not new metal, and the models' spreads there had been seen before the limit was named. Even if the 12 fields were independent, which they are not (each Detail lies inside an Overview), zero of 12 puts the one-sided 95 % upper limit on the wrong-accept rate at about 22 %. It means no bad reading got through here, not that none ever will. The margin is thin: the largest accepted error is 4.69 points.

## 4. When three models agree and are still wrong

On the two Overviews of the specimen held 9 h at 980 °C, the models agree within 0.26 and 0.75 points but read 4.69 and 4.00 points low. These carbides have a dark core and a lighter shell, both labelled. On the fast scan the models miss 81 % and 38 % of the light interior, against 4 % and 1 % of the core. The training specimens have no such shell.

This fits M23C6 growing on M7C3, which Wiengmoon et al. (2004) found as brighter shells in a 30 % Cr iron. Our alloy has about 26 % Cr, where they saw no clear effect, and we have no diffraction: it fits, it is not shown.

**Teaching the shell** (post hoc). Lighter shells painted inside the labelled carbides of the training images (ranges from the paper, labels unchanged, no image of the 9 h specimen) cut the Vilella Overview's fast error from −4.00 to −1.47 points and the Nital Overview's slow error from −3.22 to −0.38. The fast Nital scan still hides the shell (−4.18) while the models agree: there the slow scan is needed for a physical reason. The cost: slow-scan error 1.18 → 1.41 points, and 2 wrong accepts on other microscopes ([details](docs/DETAILS.md#25-e16-post-hoc-the-shared-under-call-has-a-likely-cause-and-painted-shells-fix-most-of-it)).

## 5. What counts as carbide can matter more than the model

Priyanshu Bhatia suggested measuring with the dark edge band counted as carbide and without it. In the two as-cast close-ups this moves the fraction by 13.4 and 8.9 points, more than the models' fast-scan errors there (+6.3, −4.0) and several times their slow-scan errors. The light shell moves the 9 h Overviews by 5.0 and 8.9 points. Post hoc and descriptive; the band detector is generous in places, and which definition is right is open (Priyanshu reads the band as an etched groove, not shown; [details](results/e21_count_both_ways/summary.md)).

## 6. What failed

- **The preregistered rule**, a fitted error model: 2 and 3 wrong accepts of 12 in two of three runs ([details](docs/DETAILS.md#3-how-we-got-to-e12)).
- **Retraining** with extra images, painted shells or both: better on the 12 fields, but 2, 2 and 3 wrong accepts of 35 on other microscopes; better models agree more on shared errors.
- **A dwell simulation** failed its own check on the training specimens, so there is no dwell curve.
- **A partial slow rescan** missed its accuracy bar (2.72 against 1.25 points).
- **A field-sampling error bar** failed its validation (19 of 23 tests covered; 20 needed).

## 7. Honest accounting

- The 2.5-point limit was named after the errors had been seen: on the 12 fields the rule is a description, not a test. Over the sweep from 1 to 4 points it makes no wrong accept there; on other microscopes none up to 3.0, 2 at 3.5, 3 at 4.0.
- With limits set on the training specimens only: 7 of 12 accepted, none wrong, 2.12 points; choosing the spread as the score was itself post hoc.
- On the inner folds (one training specimen predicting the other) the rule makes 2 wrong accepts: the 9 h Overviews read 5.26 and 5.36 points low by models that agree.
- Three specimens, approximate labels, nested fields. The preregistration was hashed before training; every look at held-out results is logged ([timeline](logs/held_out_looks_timeline.md)).

## 8. The blind test and the human check

**New metal.** Eight public BSE images of 26 % and 16 % Cr irons, new heat treatments and an unseen etch (Guitar and Nayak), labelled blind; models, rule and pass marks frozen first. "Transfers": mean error at most 5 points, mean IoU at least 0.6, no wrong accept. **[E19: pending]**

**A person finishes the job.** On the 8 unanswered images a person marks 100 grid dots, seeing no model output or label. "Helps": mean error at most 5 points and below the models', at most one image over 5. **[E22: pending]**

## At the microscope

`python -m ours.loop --from-cache` runs the rule as a closed loop: field by field it asks the microscope for the fast scan, for the slow scan only when the models differ by more than 2.5 points, and gives no answer when they still differ. Here the "microscope" replays saved images, each served only when asked, and the loop reproduces the results above (12 answers and 3 slow scans; on the other microscopes 27 answers, 8 without, 16 slow scans). On an SEM without a programming interface, `--folder D:/scans --fields pos01 pos02 --fold outer_AsCast` tells the operator which scan to save where and waits; with one, two methods connect it (`beam` and `acquire`, example in [`src/ours/loop.py`](src/ours/loop.py)). An optional beam limit caps a session. Not yet tried on a real microscope.

<p><img src="results/loop/loop_still_1_accept.png" width="49%" alt="Loop accepts a field from the fast scan"> <img src="results/loop/loop_still_2_slow_scan.png" width="49%" alt="Loop asks for the slow scan, then accepts"></p>

[VIDEO: link to come]

## What existed before the event

The U-Net script and the idea of a learned reliability check come from Neal's earlier public nanowire project (`github.com/neal4146/nanowire-segmentation`; no data or weights reused); also ImageNet weights, the unchanged starter code and the HCCI dataset. The 12 primary models were trained on Mon 14 Dec, 16:50 to 19:08 EST, the evening before the official start.

## Licence and data

Code: MIT ([`LICENSE`](LICENSE)). The HCCI dataset (Bachmann, Stiefel, Müller, Mücklich; doi:10.5281/zenodo.21931379) and the new-metal images (Zenodo 17952701, 17722651) are CC BY 4.0; scripts download the originals. Figures, cards, the demo and the marking pages in `tools/` contain cropped, resized, contrast-adjusted or annotated copies of some of them, under the same licence ([`tools/README.md`](tools/README.md)). The headline models saw only the 48 starter images.

---

# Details

The full write-up, with every table and its source file, is [`docs/DETAILS.md`](docs/DETAILS.md). Every command: [`REPRODUCE.md`](REPRODUCE.md). Choices written before each run: `logs/*_choices_before_run.md`. Results guide: [`results/README.md`](results/README.md).

## What the challenge asked for, and where it is

| Asked for | Where |
|---|---|
| A runnable method | `python -m ours.measure` (above); [`src/ours/measure.py`](src/ours/measure.py) |
| Fraction error in points, per specimen | 1.97 overall; as cast 2.40, 0 h 1.20, 9 h 2.31 ([tables](results/report_tables/tables.md)) |
| Segmentation IoU | Per view, mean of three models: fast BSE 0.83, slow BSE 0.89 ([E16 tables §1](results/e16_shells/tables.md)); none for the rule's answer, which averages three fractions |
| Accepted coverage | 12 of 12 at 2.5; 9 to 12 of 12 over the sweep; 27 of 35 on other microscopes ([E12](results/e12_seed_agreement_rule/summary.md)) |
| Wrong stops, both denominators | 0 of 12 fields and 0 of 12 accepted; other microscopes 0 of 35 and 0 of 27 ([tables](results/report_tables/tables.md)) |
| Error-cost-coverage plot, four controls | [Figure 2](results/figures/error_cost_coverage.png); numbers in `results/figures/error_cost_coverage_numbers.csv` |
| Random upgrades as a distribution | All 24 equal-beam assignments: 1.81 to 2.85 points, 3 as good as the rule ([tables](results/report_tables/tables.md)) |
| Acquisition sequence and cumulative cost | `agreement_log.csv`, one row per step ([example](results/cards/agreement/agreement_log.csv)) |
| A helpful extra view | The slow scan on the three unstable Nital fields: +6.26, +1.97, −7.11 → +1.69, −1.20, +0.14 points; SE did not help ([DETAILS §2.3](docs/DETAILS.md#23-preregistered-hypotheses)) |
| Confident errors | The shell fields (agree, 4 to 4.7 points off); the fitted check's confident wrong accepts ([cards](results/cards/INDEX.md), [DETAILS §3](docs/DETAILS.md#3-how-we-got-to-e12)) |
| Hard cases recognised, not discarded | All 12 answered; the 3 hard fields get the slow scan |
| Tuning on training specimens only | Not met for the 2.5 limit; limits from training specimens only in [E14](results/e14_training_thresholds/table.md) |
| Limits | Sections 3 and 7; [DETAILS §9](docs/DETAILS.md#9-assumptions-and-limits) |

## Papers that changed what we did

Found through Valency; every search is in [`VALENCY_LOG.md`](VALENCY_LOG.md).

| Paper | What we changed | What happened |
|---|---|---|
| Zenk et al. 2024; Kirscher et al. 2026 | Used disagreement between seed-trained models as the failure signal | It became the rule; it is blind to errors the models share |
| Guitar et al. 2023 | Predicted that false carbide would sit on secondary carbides; kept the shell at "fits" | Not supported: 0.4 % and 0.0 % of false carbide there |
| Dahari et al. 2025 | Added an error bar for how far one field is from the bulk metal | Failed its validation (19 of 23 tests covered); not used |

## Experiment codes

| Code | What | Status |
|---|---|---|
| E1, E2 (E10 = E1 over three seeds) | Single views; fusion of views | Preregistered |
| E3, E4 | Fitted error check; preregistered stop rule | Preregistered; failed on 2 of 3 runs |
| D1, D2 | BSE-only order; refitted per seed | Deviations; D2 failed |
| E6, E7 | Errors by phase and near edges; dwell rescue | Preregistered analyses |
| E8, E9, E11 | Fitted check on three models; extrapolation guard; spread rule | Post hoc |
| **E12** | **The rule presented here** | Post hoc; swept from 1 to 4 points |
| E13 | Dwell simulation | Failed validation |
| E14 | Limits from training specimens only | Post hoc |
| E15, E16, E17 | Retrained: extra images; painted shells; both | Post hoc |
| E18 | Partial slow rescan | Post hoc; missed its bar |
| E19 | New metal, blind labels | Pending |
| E20 | Field-sampling error bar | Failed validation |
| E21 | Carbide counted two ways | Descriptive |
| E22 | A person marks 100 dots | Pending |
| P2 | Other microscopes as a test set | Proposal, used |

## References

- Bachmann, Stiefel, Müller, Mücklich. HCCI SEM dataset v1. Zenodo, doi:10.5281/zenodo.21931379.
- Wiengmoon, Chairuangsri, Pearce (2004). ISIJ International 44(2), 396.
- Guitar, Nayak, Campo Schneider, Schmauch, Mücklich (2023). Sci Rep, doi:10.1038/s41598-023-36364-1.
- Zenk et al. (2024), arXiv:2406.03323; Kirscher et al. (2026), arXiv:2605.18329.
- Dahari et al. (2025). ImageRep, arXiv:2410.19568.
- Challenge starter code: `github.com/DL4EM/michack3-reliable-sem` (MIT). Original challenge README: [`CHALLENGE_README.md`](CHALLENGE_README.md).
