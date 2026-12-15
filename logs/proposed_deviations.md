# Proposed deviations from PREREGISTRATION.md (not yet approved)

PREREGISTRATION.md itself is unchanged (sha256 8fa5131b6426421d420442663d35464d21ada5ae94e1df9eed084d64511adc25). Entries here are proposals. Each becomes a deviation only when Neal approves it and it is copied into the Deviations section of that file.

## P1. Second arm for the stop rule: BSE only

Written 2026-12-14 19:41 EST (2026-12-15 00:41 UTC).

- Proposal: keep the preregistered rule (`bse_low` -> `se_low` -> `bse_high` -> abstain) as the primary analysis, and report a second arm beside it: `bse_low` -> `bse_high` -> abstain, with the same tolerance, risk-model form and per-fold fitting.
- Reason: on the as-cast specimen the outer models over-call carbide in `se_low` (held-out error 7.08, 14.96 and 14.08 pp for seeds 0, 1, 2; `AsCast_Overview_Nital` +18.6, +33.5 and +34.1 pp), so the preregistered order may pay for an SE image that makes the estimate worse.
- What had been seen when this was written: E1 (seed 0) and the seed spread (seeds 0-2), both single view per row; the inner cross-fitted errors (seed 0); rank correlations on held-out results computed in a review (seed spread against error, 0.63; detector disagreement against `bse_low` error, 0.43-0.71). So this arm is post hoc with respect to the single-view results.
- What had not been seen: any fusion result (E2 had not been run on the challenge data; `results/e2` did not exist), any reliability-check fit, any stop-rule result.
