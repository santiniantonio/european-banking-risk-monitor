# Methods · toy-v1

## Levels and references

Compute 100 times the component ratio for each eligible institution. CET1 uses total risk exposure amount (TREA). Tier 1 uses leverage exposure. Gross non-performing loans use total gross loans in scope. Equal-weight mean describes the average institution, median the middle position and pooled ratio the fraction of total denominator represented by total numerator. A large balance sheet can dominate the last statistic.

For each eligible target, ALL takes the other institutions. Q4 uses the same positive-TREA quartile, with linear interpolation at (n−1)p and boundary ties in the lower group. K15 orders other institutions by absolute log TREA ratio, breaking ties by identifier. The distance may be at most ln(3). Keep the first 15 before dropping unusable indicators. Never backfill. The three methods require eight eligible comparators. Changing a filter affects the display only.

For target x and peer median m in percent, signed gap = 100(x−m) bp. Midrank is 100 times the fraction below x plus half the tied fraction. Robust z divides x−m by 1.4826 times median absolute deviation from m. For zero MAD use IQR / 1.349 if positive. Otherwise leave z unavailable.

## Stress and econometrics

For CET1 fractions r, let 0 denote restated opening, a terminal adverse and b terminal baseline. D = 10,000(r₀−rₐ), G = 10,000(rᵦ−rₐ) and B = 10,000(rᵦ−r₀) in bp. Hence G = B + D. A rise under adverse gives a negative D. Book actual has its own marker and supplies a separate sensitivity.

With capital C and TREA T, average the two possible update orders. Capital contributes 5,000(Cₐ−C₀)(1/T₀+1/Tₐ). Exposure contributes 5,000(C₀+Cₐ)(1/Tₐ−1/T₀). Their sum is −D. Splitting the interaction equally gives an accounting identity. For SIM-024, −123.17 and −171.97 bp reconcile to −295.14 bp. D plus 165.17 bp of baseline growth yields G of 460.31 bp, using unrounded quantities.

Use complete paths, eligible book NPL and matching starting sources. Fit D on a constant, natural log of opening TREA in MU and NPL in pp. With reduced QR, let W = solve(R, Qᵀ). Then β = Wy, leverage h is the row sum of squared Q entries, and HC3 = W diag[(eᵢ/(1−hᵢ))²] Wᵀ. Two-sided tests and 95% intervals use a t reference with n−3 degrees of freedom. Report R² and 1−(1−R²)(n−1)/(n−3), Cook distances and deletion ranges. Reject rank deficiency, excessive conditioning and degenerate inference.

For a doubling use β for log exposure times ln(2). For one extra NPL percentage point use the NPL slope directly. Compare included and excluded means as a selection diagnostic. A difference alone cannot establish slope bias. HC3 allows heterogeneous residual variance. It leaves endogeneity, dependence and selection unresolved.

## Held queries and explanations

Shuffle sorted IDs with seeds 871, 872 and 873. For each shuffle take five interleaved groups. Train only on the other four. Use CET1 and leverage, optionally adding NPL if available. RAW centres on the reference median and divides by reference IQR. Q4 uses reference exposure cuts and robust scales within bands. A Q4 training observation leaves itself out of its band's coordinate statistics. Queries use the frozen full reference map for their band. Require eight complete comparators and nonzero scale. No preprocessing fitted on held queries. This is separate from the descriptive peer view.

| Score | Larger means more unusual within this configuration |
|---|---|
| M0 | Square root of mean squared transformed coordinates. No covariance adjustment. |
| M1 | Mean Euclidean distance to ten reference profiles. Financial distance differs from structural exposure matching. |
| M2 | Negative of Isolation Forest `score_samples` with 200 trees and seed 263. Seed 809 is a separate RAW three-input comparison only. |
| M3 | Negative of LOF novelty `score_samples` with 15 neighbours. The sign-reversed fitted `negative_outlier_factor_` is kept separate. |

For a shared comparison, withhold a design with fewer than 16 usable reference vectors, duplicate vectors or invalid support. Disclose warnings and omissions. For each pair, intersect held keys, rerank separately on the intersection and take ceil(n × budget) with all ties at the cut. Budgets are 5%, 10% and 15%. Jaccard is intersection size divided by union size. An empty intersection of eligible populations yields unavailable. At 10%, median overlap is 1/3 across 120 reference changes, with middle half from 1/3 to 1. Small lists and repeated observations limit interpretation.

For each core score, sort training IDs by their SHA-256 digest. The first five and next five form two disjoint teaching backgrounds. For each subset S retain query coordinates in S and replace the others from a single donor. Average the frozen score over donors to obtain v(S). Enumerate all orders and average the marginal increment when a coordinate enters. Baseline v(empty) plus allocations equals the score in its own units. Check both panels with absolute and relative tolerances of 1e-9. A toy game with values 2, 4, 3, 6 allocates 2.5 and 1.5. Compare sets of largest absolute contributions with ties within 1e-10. This finite identity does not identify a causal driver.

Individual displays use the first repeat. Aggregate games and overlap counts span all repeats. A held observation is neither an unseen future outcome nor a default event.
