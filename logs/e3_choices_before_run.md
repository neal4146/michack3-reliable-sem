# E3 (reliability check): choices fixed before the first run on challenge data

Written 2026-12-14 23:40 EST (2026-12-15 04:40 UTC). `results/e3` did not exist. PREREGISTRATION.md section 7 leaves these points open; they were fixed in the build brief before any E3 number was seen. Already seen at this time: E1, the seed spread, E2 (fusion), the inner cross-fitted errors, and the looks listed in logs/proposed_deviations.md and results/other_sem.

- States scored: `bse_low`; `bse_low+se_low`; `bse_low+se_low+bse_high` (the preregistered order). The BSE-only state is run only if proposal P1 is approved.
- Target: absolute error (pp) of the fused estimate at the state.
- Form: ridge only (the "one score with a threshold" alternative is not used), with the starter QualityGate algebra.
- Selectable features: uncertain share, threshold sensitivity, boundary length, Soft Dice Confidence, test-time spread, |f_BSE - f_SE|, share of differing pixels. The starter's three features are comparison only, never selectable.
- Candidates: every single feature and every pair. Selection by leave-one-region-out error on the fold's 8 cross-fitted regions.
- Fallbacks: with one detector, the constant (mean cross-fitted error) unless a candidate is strictly better; with both detectors, |f_BSE - f_SE| alone unless a candidate is strictly better. Ties: fewer features, then a fixed order.
- Map features use the fused map; where fusion fell back to the mean of fractions, the mean of the feature over the per-view maps.
- Test-time spread: std of the 8 cached member fractions, averaged over the state's views.
- Soft Dice Confidence: 2*sum(p*y)/sum(p+y), y = 1[p > 0.5], 0 for an empty denominator.
- H4 comparison: |f_BSE - f_SE| alone against the starter's three features, both fitted per fold on the same 8 regions; measured by mean |predicted - actual error| and rank correlation on the 12 held-out regions.
- Primary: outer seed 0. Secondary: the same seed-0-fitted models applied to outer seeds 1 and 2.
