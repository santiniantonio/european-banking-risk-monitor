# From disclosures to displayed statistics

The Empirical Dashboard draws on two fixed editions. Figures are author-derived using selected public facts. The monetary inputs, institution identifiers and full reference rosters are used in memory when rebuilding from official files. They are omitted from this distribution. Institution names are unique display keys within each exercise. Do not join the rosters.

## Source map

**[EBA 2025 EU-wide Transparency Exercise](https://www.eba.europa.eu/risk-and-data-analysis/risk-analysis/eu-wide-transparency-exercise)** · released 4 December 2025. Use the 2025 individual bank data, accompanying data dictionary and metadata. Select reporting period 202506, without country or residual aggregates. The EBA discontinued the series at the June 2025 reference date and points users to the [Pillar 3 Data Hub](https://www.eba.europa.eu/risk-and-data-analysis/pillar-3-data-hub) for subsequent disclosures. This release keeps the historical series separate.

- In Other templates (`tr_oth.csv`), transitional common equity tier 1 capital divided by total risk exposure amount (TREA), multiplied by 100, gives CET1 %. Use items 2520102 and 2520138, with 2520140 as the reported check. TREA is risk-weighted exposure. A ratio above 100% is possible.
- In Credit risk (`tr_cre.csv`), use the matching loan totals in the NPE template for item 2520603. Divide performance status 2 by status 0 and multiply by 100. Require like reporting scope, a reported numerator and a positive denominator. The 12 groups outside the eligible reporting scope are absent from TE6. The 107/119 fraction measures availability. It says nothing about provisions.
- TE1 and TE6 carry 119 and 107 percentages. The displayed median, arithmetic mean and inclusive linear quartiles use eligible observations after filters, with equal weight. The denominator for availability includes all groups in the filter. Zoom affects only the plot.

**Peers.** Remove the target. ALL uses the other eligible observations. Q4 assigns each positive TREA to a quartile using linear interpolation at zero-based index (n−1)p, p = 0.25, 0.5 or 0.75. Boundary ties stay in the lower band. K15 orders candidates by absolute log TREA distance, breaking ties by published key, within the inclusive range of one third to three times target TREA. Keep up to 15 before checking the indicator, with no backfill. Each method requires at least eight eligible peers. Subtract the saved peer median from the target and multiply the percentage-point difference by 100 for basis points. The PEER1 and PEER6 arrays contain 354 and 318 available comparisons. Filtering never changes a reference set. Compare direction only on common support with strictly opposite signed differences. The initial scatter window shows both gaps within 1,000 bp of zero for CET1 and within 200 bp for NPL. The 8 and 13 points outside those windows remain in the full tables and counts. Use Full extent to see them. For a target below the median, a lower reference median can bring the signed gap closer to zero.

**[EBA 2025 EU-wide Stress Test](https://www.eba.europa.eu/eu-wide-stress-test-2025)** · released 1 August 2025. Use the results database, Other templates (`TRA_OTH.csv`), metadata and dictionary. For transitional CET1 take items 2531006 and 2531007, check against 2531008, with the fact characteristic blank. Read December 2024 actual (1) separately from restated opening (11). Use December 2025, 2026 and 2027 baseline (2) and adverse (3). PATH has 512 observations. DROP has 64 endpoint bridges. The paths are conditional historical projections.

With O, B and A in percent for opening, terminal baseline and terminal adverse, depletion D = 100(O−A), scenario gap G = 100(B−A), build-up U = 100(B−O). Thus D+U = G. Negative D is retained. For opening and adverse capital C and TREA T, use common monetary units and indices 0 and 1. The signed accounting contributions, in bp, are

- capital = 5,000 (C1−C0)(1/T0 + 1/T1)
- exposure = 5,000 (C0+C1)(1/T1 − 1/T0).

Their sum is −D. Averaging the two update orders splits the interaction equally. Attribution of economic causes requires additional information.

## Limits of replay

Check the release date and item definitions before obtaining files from the original publishers. Never mix revisions silently. [Source terms](https://eba.europa.eu/find-out-about-us/legal-notice) apply. The compact [JSON](../data/observations.json) and [contract](../data/manifest.json) use ordered arrays with UTF-8 compact JSON hashes per projection, excluding the final file newline. The verifier checks all signed differences, ALL medians, coverage, key grids, endpoints and bridge sums within 1e−8 bp or percentage points as applicable. Q4 and K15 memberships, monetary ratios and individual bridge components require source data beyond this extract for a fresh reconstruction.

The [lab](../synthetic-lab/README.md) starts independently from a generator. For a functional comparison on a different runtime, generate in a disposable copy using `analyse()` in `synthetic-lab/src/presentation.py` with one numerical thread. Keep the canonical files untouched. Align records on all keys and require identical types, scope, missingness, categorical decisions, fold membership and tied selections. Use absolute tolerance 1e−8 for bp or percentage units, absolute and relative tolerances 1e−9 for scores, attributions and covariance entries. Investigate any change to a ranking or review set regardless of roundoff. This comparison is separate from the pinned byte replay. A passing numerical check alone cannot establish scientific validity.

## From the official files to the six tables

Retrieve the editions linked in [sources.json](../data/sources.json) from the EBA. Save each file unchanged at its listed relative path under an external source root. If a link moves, use the corresponding exercise database and metadata page above and check the same digest. This is a fixed-edition study. An amended download needs separate reconciliation. Keep the two exercise directories distinct, including on case-insensitive systems.

| Directory | Required for reconstruction | Additional for disclosure counts |
| --- | --- | --- |
| `te25` | `TR_Metadata.xlsx`, `tr_oth.csv`, `tr_cre.csv` | None |
| `st25` | `Metadata_TR.xlsx`, `TRA_OTH.csv` | `TRA_CRE_STA.csv`, `TRA_CRE_IRB.csv` |

Use the [README command](../README.md) with a new output directory. The CLI produces `observations.json` and `reconciliation.json` in that directory. It verifies source size, SHA-256, CSV header and row width against the map. A missing input, changed edition, duplicate dimension, nonpositive denominator or invalid scenario stops the calculation.

- **Rosters.** Use the Transparency workbook’s List of Institutions and the stress workbook’s ListOfBanks. Retain the published key and country code. Exclude the Transparency residual aggregate and its placeholder key. Preserve formal key exceptions for descriptive results. Use exact keys internally, with no successor-company substitutions. Names and domiciles are for display within their exercise.
- **Transparency.** Read periods 202506 and 202412 separately. For capital require sheet Capital and zero codes on ASSETS_FV, ASSETS_Stages, Exposure and Financial_instruments. For loans require sheet NPE, row 17 and code zero on Portfolio, Country, Country_rank, Exposure, Status and NACE_codes. Vary only Perf_Status for the ratio. Include eligible IFRS or national GAAP reporting for the June display. A blank stays unavailable. A published numerator of zero with positive gross loans is zero. No FINREP groups contribute no loan share.
- **Numerics.** Decimal arithmetic at 50-digit precision precedes conversion to floating-point percentages. Published ratios are fractions, checked within 0.01 bp before rounding. Structural distances use natural logs of positive June TREA. All peer comparisons exclude the target before taking the median. Exact sign changes count only when the product of the two unrounded gaps is negative. The paired denominators are 116 and 104. A plot window never changes them.
- **Stress test.** Require the eight period and scenario keys above for each institution. Only the matching capital dimensions are used. Compare reported fractions with recomputed ratios. The bridge averages changes with capital updated first and with TREA updated first. The accounting change is final less opening, opposite in sign to depletion.

The [reconstruction script](../scripts/rebuild_empirical.py) constructs all projections before opening the reference JSON. It checks ordered rows, counts, periods, signs and keys exactly. Absolute numerical tolerance is 1e−8 percentage points or basis points, allowing for floating-point arithmetic. The separate `identical_bytes` field is stricter. The tested reconstruction gives zero maximum absolute difference in each projection. The original source tables are not shipped. The optional counts refer to five CSV files and their Amount fields. The workbooks are rosters, not additional observations.

## Which claims can be reconstructed?

| Paper result | Evidence and scope |
| --- | --- |
| Ratios and quartiles, common support, peer sign changes, paths, gaps and signed sums | Six compact arrays. The [manifest](../data/manifest.json) specifies their field order, units through column names, scope and dates. |
| Source cell counts, monetary checks, pooled CET1, structural memberships and contributions | Original EBA inputs above. The common-size weighting is 100 × sum of CET1 capital divided by sum of TREA. |
| Observable sample selection — Section 6.1 | Stress roster plus December Transparency data using the exact screens below. The separate [study summary](../data/study.json) contains two counts, two unweighted group means in bp and the full June pooled percentage. These five scalars never change with a display filter. |
| E1 and E2 slopes, HC3 uncertainty, fit and deletion analysis | Reported study estimates and sensitivity summaries in the [Working Paper](../docs/research/EBRM_Working_Paper.pdf). The release checks the document and its consistency with the study figures. It does not rerun these regressions or publish bank-level estimation inputs. |

E2 models adverse depletion in bp with a constant, log of restated opening TREA in EUR millions and the December 2024 historical NPL share in percentage points. E1 omits the NPL term. The transparency release came four months after the stress results, so the comparison is retrospective. The stress exercise provides the dependent variable and the opening size.

From the 64 participants, require an exact December key match (62), an eligible IFRS loan share (56), no absolute actual CET1 difference over 1 bp (49), then valid identifier form and check digits (47). Seven of nine discrepancies remain after the first two screens. The nine flagged differences do not establish which observation, if any, is in error. Formal identifier checks also cannot prove reporting comparability. The difference in mean depletion compares the 17 excluded with the 47 included banks. It does not identify a causal effect or demonstrate slope bias.
