# European Banking Risk Monitor · Synthetic Quant Lab

**Independent student research · Synthetic Data — Portfolio Demo / Educational only**

How much can a change in the comparison group move an institution's apparent position? Explore 100 fictional balance sheets, follow the calculation back to the inputs and test the sensitivity of the result. Every value comes from an artificial generator. No real institution, forecast, default label or investment recommendation is represented here.

## Open in a local browser

Open [the static dashboard](dashboard/index.html) directly in a modern browser with JavaScript and Web Crypto enabled. It is self-contained. No server, account, dataset or Python session is needed to explore it. The standalone file was exercised locally in Chrome on Windows. The JSON export is [available separately](examples/results.json).

### A short investigation

1. **Indicators** opens on Demo Bank 024. Compare 16.48% cohort median CET1 with the 16.92% pooled ratio. Search for SIM-001 to see why a high ratio can coexist with a small denominator. Use Reset view to return.
2. **Peer benchmarks** keeps Demo Bank 024 at 16.24%. Switch from Q4 to K15. The signed difference moves from −160.48 to +2.97 bp because the reference median changes. Try Next sign reversal. A different position requires a question about comparability.
3. **Data quality** with NPL selected separates a reported zero at SIM-002 from an unknown input at SIM-004. In **Stress paths**, switch horizons and reconcile the adverse loss with the baseline gap.
4. **Econometrics** shows how nine unavailable loan ratios and one scope exception narrow the example to 90 observations. Both slope intervals span zero. **Anomaly & XAI** compares three review budgets and two donor panels. A contribution can change even when the score stays fixed.

On narrow screens choose Section. Tables scroll within their cards. Tab reaches the skip link, controls and expandable method notes. If the payload fails its integrity check, restore the intact package before retrying.

## Reproduce from a complete clean copy

Use CPython 3.12.10 on Windows with the exact installed versions in [requirements.txt](requirements.txt) and standard-library SQLite. Keep environments and scratch files outside this directory. From the directory containing this README run

```powershell
python scripts/reproduce.py
```

The command checks the inventory and hashes, generates the ledger in memory, rebuilds every calculation and the HTML, and refuses byte differences before rewriting the three products. It runs the unit suite, checks the manifest again and re-emits [CHECKSUMS.txt](CHECKSUMS.txt). Extra files, missing inputs or modified bytes invalidate this snapshot. No automatic installation or network input occurs. Keep UTF-8 and original line endings. This is a fixed, verifiable teaching snapshot. A different runtime may produce other floating-point bytes.

## What is tested

- Synthetic generator → row and group checks in Python and in-memory SQL → indicator denominators and frozen structural peers.
- Scenario paths → accounting bridge → fixed regression with HC3 uncertainty, rank checks and deletion diagnostics.
- Reference-only transforms → repeated held-out scoring → overlap on common support → exact finite Shapley games.
- Export → embedded data digest → browser views. The suite includes malformed inputs, a query mutation, a two-player allocation example and negative file checks. For the generated sample the largest absolute allocation residual is below 1e-12 score units. No test establishes predictive skill.

Read [architecture](docs/architecture.md), [field definitions](docs/data_dictionary.md), [methods](docs/methodology.md), [origin](docs/sources.md), [limitations](docs/limitations.md) and [model risk](docs/model_risk_and_governance.md).

## Authorship and scope

The student researcher defined the questions, directed the work and set the limits on its use. AI assisted software development, automation, analysis, technical checks and documentation. No claim of independent validation or institutional endorsement is made. This module is self-contained and reads no empirical data. See [NOTICE](NOTICE.md) for reuse status.
