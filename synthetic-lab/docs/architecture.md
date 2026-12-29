# Architecture and replay

| Stage | Local component | Contract |
|---|---|---|
| Generation | `src/generator.py` | A seeded local random stream returns two related lists. No import adapter. |
| Boundary | `src/data_quality.py` | Reject inconsistent types, keys, context, units and components. SQLite in memory checks eligibility, totals and source disagreement. No persistent database is required for 900 rows. |
| Descriptive | `src/indicators.py` and `src/peer_benchmarking.py` | Emit cell provenance, summaries and three frozen references per measure. |
| Conditional | `src/stress_analysis.py` and `src/econometrics.py` | Consume the paths and a defined subset of balance-sheet characteristics. No anomaly inputs. |
| Held queries | `src/anomaly_xai.py` and `src/comparison.py` | Split before reference fitting. Compute scores, comparisons, finite games and warnings. |
| Presentation | `src/presentation.py` and `dashboard/` | Assemble local SVG, CSS, JS and a digest-checked data block. No model executes in the browser. |
| Integrity | `src/integrity.py` and `scripts/reproduce.py` | Closed file catalogue, byte replay, tests and ordered hashes. |

One file per computational responsibility keeps the import chain small. The CLI prepends the local source folder and suppresses bytecode caches. Run in a writable copy with the exact dependency set and no local environment directory. A single native thread limit surrounds the calculation and tests. The random stream, sorted identifiers, comparison order and compact sorted-key JSON are fixed. Nonfinite numeric output is rejected. The HTML has a restrictive content policy with inline script and style hashes. A payload failure removes the views.

The manifest covers every catalogue entry except itself. Repository internals are outside this source manifest. Verify the trusted package digest separately. A party able to change both the code and its digest could bypass an internal comparison. The input authority here is the generator itself. Do not edit the fixture to admit external records.
