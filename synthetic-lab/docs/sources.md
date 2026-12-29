# Origin of the teaching data

Every row is computed in `src/generator.py`. The fictitious cohort has 100 members to give five held groups of 20 and structural quartiles of 25, with room for missing inputs. Seed 43821 is a fixed teaching constant. No target distribution was estimated. The four colour labels rotate through the roster.

- Most risk exposures follow 400 × 1.029 to the power of the row index, with a small uniform increment. Capital ratios draw from an illustrative range of 8.5% to 25.5%. Independent factors construct Tier 1 capital, leverage exposure, loans and impaired amounts. The growth ladder supplies local neighbours across different scales.
- A single small exposure of 70 MU with a 53% capital ratio tests both tails and local support. One zero impaired balance, five unknown inputs, three outside-scope rows and one zero loan book exercise reporting logic. Components are rounded to six decimal places in MU.
- Actual balances agree across the two teaching sources except at SIM-042, where the generated scenario actual uses a 1.07 multiplier on capital. Keep both records. Restatement changes both components. The baseline uses positive capital growth and a fixed exposure factor. The adverse path varies both rates, with a positive capital path every thirteenth institution to illustrate signed depletion.

These choices teach arithmetic and failure modes. They do not model an observed economy. There is no calibration dataset, scraper, external disclosure, external illustration or reference to a live institution. The pinned scientific stack is listed in [the environment specification](../requirements.txt).
