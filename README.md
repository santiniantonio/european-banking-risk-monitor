# European Banking Risk Monitor

**Antonio Gabriele Santini** · MSc student in Quantitative Finance & Insurance, University of Turin

**[MIT](LICENSE) applies only to original software.** See [NOTICE](NOTICE.md) for data, publication and artwork rights.

[Home](docs/index.html) · [Empirical Dashboard](docs/empirical/index.html) · [Synthetic Quant Lab](docs/synthetic/index.html) · [Working Paper · PDF](docs/research/EBRM_Working_Paper.pdf)

**How much does a bank’s position depend on the comparison group?** In June 2025, **16 of 116** banking groups with both benchmarks switched sides of the peer median for their CET1 ratio. Changing the reference moves the comparison even when the bank’s reported inputs stay fixed.

[![Home page showing the common sample and the BNP Paribas comparison](assets/home.png)](docs/index.html)

## A three-minute tour

1. **[Change peers](docs/empirical/index.html#peers).** BNP Paribas has a transitional CET1 ratio of 12.46%. Replacing the 29 peers in its TREA quartile with 10 nearby-size peers moves the gap from −418.91 to −142.95 basis points. Use the scatter plot and its linked list to inspect a sign reversal.
2. **[Compare scenarios](docs/empirical/index.html#stress).** For Erste Group, start at the restated opening. The 2027 adverse decline is 356.75 bp. The gap between terminal scenarios is 566.17 bp. The distinction matters for all 64 participants.
3. **[Explore the separate lab](docs/synthetic/index.html#anomaly).** Test how reference data affect attribution for a fictional institution. The lab runs on 100 artificial balance sheets. Its models never score the empirical banks.
4. **[Read the paper](docs/research/EBRM_Working_Paper.pdf#page=12).** The 17 excluded banks have 201.41 bp higher mean depletion than the 47 included banks. This selection contrast cannot establish coefficient bias. Both HC3 slope intervals include zero.

[![Erste Group conditional CET1 paths and restated opening](assets/stress.png)](docs/empirical/index.html#stress)

[![Synthetic Quant Lab comparing two explanation backgrounds](assets/lab.png)](docs/synthetic/index.html#anomaly)

## Open and verify

For the hosted version use the [project Pages address](https://santiniantonio.github.io/european-banking-risk-monitor/). For a local copy download the repository, extract it and open `docs/index.html` in a modern browser with JavaScript and Web Crypto. The links above refer to files in the tree. GitHub’s repository viewer displays HTML source. The Pages site or the extracted files provide the interactive views. No installation, account, API key or data retrieval is needed for either app.

If the browser restricts local files, serve only `docs` with `python -m http.server 8000 --bind 127.0.0.1 --directory docs`. Open the loopback address 127.0.0.1 on port 8000 and stop with Ctrl+C. Pages use system fonts and inline SVG. No external runtime resources or analytics are requested by the applications. Intentional source links leave the site. Hosting providers may process connection data.

### Reproduce the snapshot

Use a clean checkout, keep all environments and outputs **outside** it, and preserve the original bytes. Windows PowerShell, CPython 3.12.10, 64-bit, from the repository root:

```powershell
py -3.12 -m venv ..\.ebrm-env
$Py = '..\.ebrm-env\Scripts\python.exe'
& $Py -m pip install --only-binary=:all: -r requirements.txt
& $Py -m pip check
& $Py -B scripts/verify.py --build
& $Py -B synthetic-lab/scripts/reproduce.py
```

POSIX equivalent, supplied for portability. Exact replay was tested on Windows only.

```sh
python3.12 -m venv ../.ebrm-env
py=../.ebrm-env/bin/python
"$py" -m pip install --only-binary=:all: -r requirements.txt
"$py" -m pip check
"$py" -B scripts/verify.py --build
"$py" -B synthetic-lab/scripts/reproduce.py
```

- **[Verification](scripts/verify.py)** checks the closed file catalogue, [digests](CHECKSUMS.txt), every empirical record, embedded data, links, content policies and media. It runs the public test suite. Omit `--build` for a read-only check. The flag re-emits only verified byte-identical static outputs from the templates. The typeset PDF and raster artwork are checked as fixed assets. A published checksum detects changes relative to a trusted copy.
- **[Synthetic replay](synthetic-lab/README.md)** uses the exact interpreter, pinned scientific packages and one numerical thread. The ledger, results and standalone app must match byte for byte. It runs 20 additional tests. [Methods](synthetic-lab/docs/methodology.md) cover regression, held-out scoring and exact marginal Shapley calculations. Different builds of numerical libraries may change bytes.
- **[Source reconstruction](methods/research.md)** starts with independently obtained EBA files. Read [the source map](data/sources.json), including filenames, official URLs, SHA-256 values and CSV headers. Place the files in the prescribed subdirectories of `../eba`. Choose a **new** destination, then run the following using the same environment.

```powershell
& $Py -B scripts/rebuild_empirical.py --source-root ../eba --output-dir ../rebuilt --count-cells
```

For POSIX use `"$py"` in place of `& $Py`. Five inputs generate all 1,474 records. Omit `--count-cells` to skip the two additional files for disclosure counts. No script downloads data. The local seven-file reconstruction matched the compact JSON exactly. The paper’s retrospective estimates are reported results. Source replay reconstructs eligibility and group means without fitting empirical models.

## Scientific boundaries and credit

Source data come from the European Banking Authority’s [2025 Transparency Exercise](https://www.eba.europa.eu/risk-and-data-analysis/risk-analysis/eu-wide-transparency-exercise) and [2025 EU-wide Stress Test](https://www.eba.europa.eu/eu-wide-stress-test-2025). The [EBA](https://www.eba.europa.eu/risk-and-data-analysis/risk-analysis/eu-wide-transparency-exercise) discontinued the Transparency Exercise at the June 2025 reference date. This snapshot uses the 4 December 2025 publication. For later disclosures see the [Pillar 3 Data Hub](https://www.eba.europa.eu/risk-and-data-analysis/pillar-3-data-hub). Comparability requires a separate assessment.

The selections, transformations and interpretations are the author’s responsibility. The two exercises have different reporting populations and release dates. An exact key match does not establish common scope. Nine December 2024 CET1 discrepancies over one basis point remain unresolved.

The author directed the research, checked selected bank calculations and reviewed the interpretation. AI assisted engineering, quantitative checks, analysis, writing and design. This student research has no institutional endorsement or independent validation. Scenarios are conditional projections. The results do not establish causality, predict default or provide supervisory ratings or investment advice.

[CC0 1.0](CC0-1.0.txt) is confined to the specified synthetic outputs. EBA terms remain separate. The typeset paper is provided as a PDF. Its LaTeX source is retained by the author. The paper, branding, text, illustrations and screenshots are reserved where applicable.
