# Every look at held-out results before a decision was fixed (timeline)

Moved here unchanged from the earlier README draft (commit `66fe28f`, section 5), so the README can link to it. The detailed record of the 14 Dec looks is `logs/held_out_looks_review_2026-12-14.md`.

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

Added after the move (15 Dec): E13 choices committed at 15:13 EST (`logs/e13_dwell_choices_before_run.md`, before any E13 number); E13 validation run at 15:18–15:20 EST on the training specimens only; no held-out field was simulated because the validation failed (`results/e13_dwell/summary.md`).
