# Field guide · toy-v1

## Generated inputs

`synthetic_data/ledger.json` holds `seed`, `version`, `balances` and `paths`. MU means millions of fictional currency units. One percentage point (pp) is 100 basis points (bp). Year is an abstract index.

| Fields | Meaning and grain |
|---|---|
| `key`, `name`, `zone` | SIM-001 through SIM-100, corresponding Demo Bank names and four arbitrary colour zones. |
| `row`, `source`, `basis`, `year`, `unit` | Physical locator, synthetic source, convention, abstract year and MU. One B row per institution at year 0. S rows are unique on institution, year and context. |
| `cet`, `trea` | Common equity Tier 1 capital and total risk exposure amount on the stated basis. TREA is strictly positive. |
| `tier1`, `exposure` | Tier 1 capital and positive leverage exposure. |
| `scope`, `npl`, `gross` | Loans or outside scope, gross impaired loans and gross loans. Scope precedes missing data and denominator checks. |
| `context` | TOY-S has actual and restated at year 0, then baseline and adverse in years 1, 2 and 3. Actual uses book basis. The other seven use scenario basis. |

For a trace, read SIM-024 → CET1 → lineage → B-024.cet and B-024.trea in TOY-B. The peer target retains this value. S-024-1 locates the restated opening used for the depletion. All amounts are totals at their own grain. Never add scenarios together.

## Derived output

`examples/results.json` contains the following groups. Null is unavailable, with the reason carried in the reporting state or availability metadata.

- `banks` exposes each ratio in percent with input amounts, reporting status and lineage. `totals` holds eligible counts and three summaries. `checks` includes SQL aggregates and the artificial difference in bp.
- `peers.results` maps key, measure and method to structural slots, eligible count, median in percent, signed gap in bp, midrank percent, dimensionless z, scale rule and status. `cuts` are in MU.
- `paths` stores eight percentages in actual, restated, three baseline, three adverse order. `D`, `G`, `B` and accounting contributions are in bp. `opening` is restated TREA in MU.
- `ols` stores the sample and exclusions, coefficient table, covariance, residuals, influence, flow and included versus excluded means. Diagnostics follow the included keys in order.
- `ml.folds` records split indices, held keys, reference fingerprints, panel identifiers, omissions and checks. `examples` inside `ml` contains first-repeat profiles by key, representation and model. Coalition array index is a bit mask in CET1, leverage, optional NPL order. `comparisons` records paired list counts for all folds and budgets. `summary` reports quartiles and support ranges. Scores and allocations use model-specific units.
