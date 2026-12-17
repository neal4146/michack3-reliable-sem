# E23: the same rule and the same 2.5-point limit on freshly trained models. Choices fixed before any training

Written Thu 17 Dec 2026, 01:38 EST, and pushed (commit 83a006a, 01:39) before the first new model is trained.

## Why

The 2.5-point limit of E12 was named after the errors of seeds 0, 1 and 2 had been seen, and the closest accepted error was 4.69 points against a 5-point tolerance. Anyone may ask: did the limit only suit those nine models? New labels on new metal (E19) would be the better test, but no labels exist. This test needs none: the limit and the rule stay frozen, the models are new.

## What had been seen

Everything in `logs/held_out_looks_timeline.md`: the errors of all 12 held-out fields and of the 35 fast BSE images from other microscopes, for seeds 0 to 2 and for the retrained models (E15 to E17). No starter-only model with another seed has ever been trained. **So this is a fresh test of the models' randomness, not of new metal. The fields, labels and limit are the old ones.**

## Training

Nine outer models: the three folds of E12, seeds 3, 4 and 5. Same command, code, settings and 48 starter images as seeds 0 to 2 (`python -m ours.train --data data/processed --train-data data/processed_full --fold outer_<S> --seed <k>`), final-step weights, nothing selected. If a run crashes it is repeated with the same seed. No other seed is tried.

## Main test: one fresh trio

Seeds 3, 4, 5 take the place of seeds 0, 1, 2 in the rule of E12 (`src/ours/agreement.py`, limit 2.5, unchanged), once, on
- the 12 held-out fields, and
- the 35 fast BSE images from the other microscopes.

Reported next to the old trio: wrong accepts (more than 5 points off), answered, mean error, largest accepted error, beam, per field. The sweep from 1 to 4 points is shown for information.

## Second test: every trio

All 20 trios that can be drawn from seeds 0 to 5 (1 old, 1 fully new, 18 mixed), same rule, same limit. Reported: how many trios make 0, 1, 2 or more wrong accepts on each set; which fields they fall on; the range of error and beam. The trios share models and fields, so this is a spread, not 20 independent tests, and no confidence interval is computed from it.

## Predictions, written now

1. Wrong accepts on the 12 fields, if there are any, fall only on the two Overviews of the specimen held 9 h at 980 C (the light shell the training metal does not have; `Q980_9h_AC_Overview_Nital`, `Q980_9h_AC_Overview_Vilella`). Their errors with seeds 0 to 2 were -4.69 and -4.00, so a small shift is enough to pass 5 points. We expect that some trios will do this.
2. The three fields that needed the slow scan with seeds 0 to 2 (all Nital, 0.3 us) are again the ones most often sent to it.
3. No bad fast scan from another microscope is accepted **from the fast scan** by the fresh trio.

## Reading, fixed now

- **"Holds up":** the fresh trio makes no wrong accept on either set.
- **"Holds up except where explained":** its wrong accepts are only on images of the two 9 h Overviews, on either set.
- **"Fails":** any other wrong accept.

Whatever comes out goes into the README, the summary and the video next to the E12 numbers, with the same prominence. The E12 headline is not replaced by a better-looking trio, and no limit is changed afterwards.
