# Know when to stop: is the fast SEM scan enough?

**A slow SEM scan uses 20 to 33 times the beam of a fast one. We measure the carbide fraction of cast iron from the fast scan, and a simple rule decides when that is enough. Three trained models read the same image. If they agree, accept. If not, scan slowly. If they still disagree, give no answer.**

1. **It saves beam.** On 12 fields from specimens the models never saw, it used 28 % of the beam of always scanning slowly. Mean error: 2.0 points. No answer was more than 5 points off.
2. **It passed a blind test on new metal.** A team member labelled five public images; models, rule and pass marks were fixed first. 11 of 15 readings were accepted, all within 1.6 points. The one bad reading, 21 points off, was refused.
3. **We know where it is blind, and why.** Three models can agree and all be wrong. Here they all missed a light shell around the carbides that they had never been shown.

![Spread of the three models against the error of the fast reading, for 12 held-out fields and 35 fast scans from other microscopes, with beam cost](results/figures/headline_v2.png)

| | (a) 12 fields, held-out specimens | (b) Same fields, 3 other microscopes | (c) Blind test: 5 images of new metal, 3 model sets |
|---|---|---|---|
| Readings more than 5 points off | 2 of 12 | 10 of 35 | 1 of 15 |
| Of those, accepted as they were | 0 | 0 | 0 |
| Answered | 12 of 12 | 27 of 35 | 11 of 15 |
| Answers more than 5 points off | 0 | 0 | 0 |
| Mean error of the answers (points) | 1.97 | 2.03 | 0.72 |
| Beam, × the fast scans (always slow) | 7.25 (26) | 7.21 (14) | slow scans only |

*Points* are percentage points of carbide area. *Beam* is dwell time × pixels, the challenge's cost measure, not time or electron dose. In (a) and (b) the first two rows are about the fast scan.

**Try it:** [demo in the browser](https://neal4146.github.io/michack3-reliable-sem/demo/) · [run it in Colab](https://colab.research.google.com/github/neal4146/michack3-reliable-sem/blob/main/notebooks/02_try_our_method.ipynb) · or on your computer (setup in [`REPRODUCE.md`](REPRODUCE.md)):

```
python scripts/fetch_weights.py --fold outer_AsCast                            # download three trained models
python -m ours.measure bse_low.png [--high bse_high.png] --fold outer_AsCast   # your own images
```

It prints each step, the decision and the beam used. If it needs the slow scan and has none, it answers `REQUEST bse_high`.

## 1. The question

The carbide fraction of high-chromium cast iron governs its wear resistance. In a backscattered-electron (BSE) image the Cr-rich M7C3 carbide is darker than the iron matrix, because its mean atomic number is lower. The fast scan (0.3 or 0.5 µs per pixel against 10 µs) collects 20 to 33 times fewer electrons per pixel, and the noise at carbide edges moves the measured fraction. **When is the fast scan enough, on metal the models never saw?**

What the microscope shows decides the answer:
- **Detector.** The secondary-electron image follows relief and etch, not composition. In one as-cast field, 88 % of its false carbide lay on austenite. We use BSE only.
- **Dwell and etch.** All three fields that needed the slow scan were Nital-etched and scanned at 0.3 µs; no Vilella field (0.5 µs) did. These data cannot separate dwell from etch.

Data: the public HCCI dataset, three specimens (as cast; 980 °C for 0 h; 980 °C for 9 h), four fields each. We train on two specimens and test on the third, three times.

## 2. The rule

One U-Net is trained three times on the two training specimens, with different random seeds.
1. The three models read the fast BSE scan. If their fractions are within 2.5 points of each other, accept the mean.
2. Otherwise take the slow scan, combine it with the fast one, and ask again.
3. If they still disagree, give no answer.

Nothing is fitted and no label is used. Three models triple the computing, not the beam. The idea came from papers found through Valency ([table](#papers-that-changed-what-we-did)).

## 3. Does it save beam?

Yes, on these 12 fields: 1.97 points of error at 7.25 fast scans of beam, against 1.44 points at 26 for always scanning slowly. Choosing the slow scans at random, at the same beam, gives 1.81 to 2.85 points over all 24 ways and lets through up to 2 wrong answers; 3 of the 24 do as well as the rule. Answering the training mean is 14.26 points off.

![Error against beam on the 12 held-out fields for the rule and the four controls, with coverage](results/figures/error_cost_coverage.png)

On three other microscopes (Helios G4 PFIB, Zeiss Gemini, VEGA3; no retraining), 10 of the 35 fast scans were more than 5 points off. The rule accepted none of them: 7 got no answer and 3 were within 5 points after the slow scan. Always scanning slowly still left 6 of 35 wrong.

## 4. Is it luck?

It could be. We named the 2.5-point limit after seeing the errors in (a) and (b), and the closest accepted answers are 4.69 and 4.94 points off. So we ran a new test, with its rules pushed to this repository before it started.

**New metal, blind labels.** Five public BSE images of 26 % and 16 % Cr irons with other heat treatments and an etch the models never saw (Guitar and Nayak). Chenxuan Zhang labelled them without seeing any model output. All three pass marks were met: mean error 2.25 points (limit 5), mean overlap with the labels (IoU) 0.62 (limit 0.6, so only just), no wrong answer accepted.

![The 15 readings of the blind test, and the one bad reading that was refused](results/figures/new_metal.png)

The limits of this test: the fields hold little carbide (1.4 to 17.5 %), so being within 5 points is easy there, and the mean relative error is 37 %. No fast scans exist for this metal, so only "accept or refuse" was tested. Five images, one labeller, same laboratory. We had chosen eight images; three were not labelled in time ([details](results/e19_new_metal/summary.md)).

## 5. When three models agree and are still wrong

On the two overview fields of the specimen held 9 h at 980 °C, the models agree within 0.26 and 0.75 points but read 4.69 and 4.00 points low. These carbides have a dark core and a lighter shell, and the labels count both. On the fast scan the models miss 81 % and 38 % of the light part, but only 4 % and 1 % of the core. The training specimens have no such shell.

![Top: the light shell the models miss. Bottom: the dark edge band in the as-cast specimen](results/figures/what_fools_the_models.png)

This fits M23C6 growing on M7C3, which Wiengmoon et al. (2004) saw as brighter shells in a 30 % Cr iron. Our alloy has about 26 % Cr, where they saw no clear effect, and we have no diffraction. So it fits; it is not shown.

**Can the models learn it?** We painted lighter shells into the training images and retrained. On one field the slow-scan error fell from −3.22 to −0.38 points. The fast scan still hides the shell (−4.18): there the slow scan is needed for a physical reason. But the retrained models accepted 2 wrong answers on the other microscopes, so we did not adopt them ([details](docs/DETAILS.md#25-e16-post-hoc-the-shared-under-call-has-a-likely-cause-and-painted-shells-fix-most-of-it)).

## 6. What counts as carbide can matter more than the model

In the as-cast close-ups a dark band 0.2 to 0.4 µm wide lines the carbides. Priyanshu Bhatia reads it as an etched groove, and suggested measuring with it and without it. That choice moves the fraction by 13.4 and 8.9 points, more than the models' fast-scan errors there (+6.3 and −4.0). Counting the light shell or not moves the 9 h overviews by 5.0 and 8.9 points. Which definition is right is open ([details](results/e21_count_both_ways/summary.md)).

## 7. What failed, and what to keep in mind

- **Our first rule failed.** The one we registered before training, a fitted error model, accepted 2 and 3 wrong answers of 12 in two of three runs ([details](docs/DETAILS.md#3-how-we-got-to-e12)). The rule shown here came after it.
- **Better models were not safer.** Retraining with extra images, painted shells or both read the 12 fields better, but accepted 2 or 3 wrong answers of 35 on other microscopes.
- **Three more ideas failed their own checks:** a simulation of shorter dwell, a partial slow rescan, and an error bar for how well one field stands for the bulk metal.
- **Small numbers.** Three specimens, and each close-up lies inside an overview. Even with 12 independent fields, zero wrong of 12 only says the true rate is probably below 22 %.
- **Other limits.** With limits set on the training specimens only, the rule accepts 7 of 12 and none wrong. When one training specimen predicts the other, it accepts 2 wrong answers, both 9 h overviews. Labels are approximate.

Every look at held-out results is logged with its time ([timeline](logs/held_out_looks_timeline.md)).

## 8. At the microscope

`python -m ours.loop` runs the rule as a closed loop. Field by field it asks for the fast scan, asks for the slow scan only when the models disagree, and logs the beam. Here the "microscope" replays saved images, each served only when asked, and the loop reproduces columns (a) and (b). For a real SEM, it can tell the operator which scan to save next (`--folder`), or be connected with two functions ([`src/ours/loop.py`](src/ours/loop.py)). It has not been tried on a real microscope.

<p><img src="results/loop/loop_still_1_accept.png" width="49%" alt="Loop accepts a field from the fast scan"> <img src="results/loop/loop_still_2_slow_scan.png" width="49%" alt="Loop asks for the slow scan, then accepts"></p>

When the rule gives no answer, a person could finish the job by marking 100 grid dots on the image. The page and the scoring rules are ready ([`tools/dot_check/`](tools/dot_check/index.html)), but nobody has marked the dots yet, so we claim nothing about it.

## 9. Team, earlier work, licence

**Team.** Neal (models, rule, analysis); Chenxuan Zhang (blind labels; checked this repository from a fresh clone on another computer); Priyanshu Bhatia (SEM advice: why SE fails after Nital, the dark band).

**Before the event.** The U-Net script and the idea of a learned reliability check come from Neal's public project [nanowire-segmentation](https://github.com/neal4146/nanowire-segmentation) (no data or weights reused). We also used ImageNet weights, the unchanged starter code and the HCCI dataset. The 12 first models were trained on Monday 14 Dec, 16:50 to 19:08 EST, the evening before the official start.

**Licence.** Code and trained models: MIT ([`LICENSE`](LICENSE)). The HCCI dataset (Bachmann, Stiefel, Müller, Mücklich; doi:10.5281/zenodo.21931379) and the new-metal images (Guitar and Nayak; Zenodo 17952701, 17722651) are CC BY 4.0. Figures, cards, the demo and the pages in `tools/` contain cropped, resized, contrast-adjusted or annotated copies of some of them, under the same licence.

---

# For judges: where everything is

Full write-up with every table: [`docs/DETAILS.md`](docs/DETAILS.md). Every command: [`REPRODUCE.md`](REPRODUCE.md). Choices written before each run: `logs/*_choices_before_run.md`. Guide to the result folders and experiment codes: [`results/README.md`](results/README.md).

## What the challenge asked for

| Asked for | Where |
|---|---|
| A runnable method | `python -m ours.measure` (above); [`src/ours/measure.py`](src/ours/measure.py) |
| Fraction error in points, per specimen | 1.97 overall; as cast 2.40, 0 h 1.20, 9 h 2.31 ([tables](results/report_tables/tables.md)) |
| Segmentation IoU | Mean of three models: fast BSE 0.83, slow BSE 0.89 ([tables](results/e16_shells/tables.md)); new metal 0.62. None for the rule's answer, which averages three fractions |
| Accepted coverage | 12 of 12 at the 2.5 limit, 9 to 12 over limits from 1 to 4; 27 of 35 on other microscopes ([summary](results/e12_seed_agreement_rule/summary.md)) |
| Wrong stops, both denominators | 0 of 12 fields and 0 of 12 accepted; other microscopes 0 of 35 and 0 of 27 ([tables](results/report_tables/tables.md)). Other limits: none wrong on the 12 fields from 1 to 4; on other microscopes 2 at 3.5 and 3 at 4.0 |
| Error-cost-coverage plot, four controls | [Figure in section 3](results/figures/error_cost_coverage.png) ([numbers](results/figures/error_cost_coverage_numbers.csv)) |
| Random upgrades as a distribution | All 24 equal-beam choices: 1.81 to 2.85 points ([tables](results/report_tables/tables.md)) |
| Acquisition sequence and cumulative cost | `agreement_log.csv`, one row per step ([example](results/cards/agreement/agreement_log.csv)) |
| A helpful extra view | The slow scan on the three unstable Nital fields: +6.26, +1.97, −7.11 → +1.69, −1.20, +0.14 points |
| Confident errors | The shell fields, section 5; the first rule's wrong accepts ([cards](results/cards/INDEX.md)) |
| Hard cases recognised, not discarded | All 12 answered; the 3 hard fields get the slow scan |
| Tuning on training specimens only | Not met for the 2.5 limit; limits from training specimens only are [here](results/e14_training_thresholds/table.md) |

## Papers that changed what we did

Found through Valency; every search is in [`VALENCY_LOG.md`](VALENCY_LOG.md).

| Paper | What we changed | What happened |
|---|---|---|
| Zenk et al. 2024; Kirscher et al. 2026 | Used disagreement between models trained with different seeds as the warning sign | It became the rule. It is blind to errors the models share |
| Guitar et al. 2023 | Predicted that false carbide would sit on secondary carbides; kept the shell at "fits" | Not supported: 0.4 % and 0.0 % of false carbide there |
| Dahari et al. 2025 | Added an error bar for how far one field is from the bulk metal | Failed its check (19 of 23 tests covered, 20 needed); not used |

## References

- Bachmann, Stiefel, Müller, Mücklich. HCCI SEM dataset v1. Zenodo, doi:10.5281/zenodo.21931379.
- Guitar, Nayak. New-metal images. Zenodo, doi:10.5281/zenodo.17952701 and doi:10.5281/zenodo.17722651.
- Wiengmoon, Chairuangsri, Pearce (2004). ISIJ International 44(2), 396.
- Guitar, Nayak, Campo Schneider, Schmauch, Mücklich (2023). Sci Rep, doi:10.1038/s41598-023-36364-1.
- Zenk et al. (2024), arXiv:2406.03323; Kirscher et al. (2026), arXiv:2605.18329.
- Dahari et al. (2025). ImageRep, arXiv:2410.19568.
- Challenge starter code: `github.com/DL4EM/michack3-reliable-sem` (MIT). Original challenge README: [`CHALLENGE_README.md`](CHALLENGE_README.md).
