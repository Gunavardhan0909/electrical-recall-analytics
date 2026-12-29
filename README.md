# Which electrical recalls should a specialist review first?

**Gunavardhan Reddy Aleti · Independent student project · December 2026**

A quality team needs to review incoming U.S. recalls for engineering lessons. Every release gets a human safety screen. With a limited number of deeper reviews, which ordering brings the most relevant electrical products to a specialist in the first weekly batch?

In a retrospective replay of 422 releases in 2025, six slots per week allowed 285 first reviews. A glossary covering full descriptions reached 128 of 138 relevant notices. Using a statistical score to break ties raised that to **133 of 138**. Date order reached 93. Five relevant cases still needed follow-up. **Pilot the glossary, run the model alongside it and keep a named reviewer for overflow.**

| With the same weekly limit | First-batch hits | Relevant notices left | Coverage |
| --- | ---: | ---: | ---: |
| Date and ID | 93 | 45 | 67.4% |
| Keyword matches first | 128 | 10 | 92.8% |
| Model score only | 126 | 12 | 91.3% |
| Keyword matches, then score | 133 | 5 | 96.4% |

The incremental gain over rules was concentrated in four of 51 active weeks. These are scheduling scenarios based on public data. There is no employer implementation, health outcome or verified savings claim.

![Relevant notices reached by three scheduling rules as capacity increases](docs/coverage.png)

## Who lost a review slot?

The [paired comparison](VERSIONS.md) shows seven relevant notices moving into the first batch and two dropping out. Review both displaced IDs before choosing a scheduling rule. The [two-person pilot](review_pilot/README.md) tests whether readers agree on scope.

## Where to start

1. Read the [five-page decision brief](outputs/Recall_Decision_Brief.pdf). Trace the Yoto remedy change on page 4.
2. Open [Recall_Review.xlsx](outputs/Recall_Review.xlsx) on a Mac or Windows PC. Change Dashboard C7 from 6 to 4 and 7. Sort the Queue sheet by week and Assisted rank. See what changes in the first batch.
3. Follow the [20-phase walkthrough](docs/Walkthrough.md) to rebuild the study and learn the decisions behind it. The [data dictionary](docs/Data_contract.md) includes sources, linkage rules and the Excel mapping.
4. Use the [practice batch](examples/July21/review.csv) with the [quality playbook](docs/Quality_playbook.md). The [five deferred notices](analysis/deferred.csv) are important tests for a human reviewer.
5. On Windows, open the [Power BI project](PowerBI/Recall.pbip) inside its complete folder. [Refresh and test instructions](PowerBI/README.md) include the expected numbers. Desktop rendering and refresh await a Windows test.

## Interactive Python lab

Open [Recall_Lab.ipynb](Recall_Lab.ipynb) for a worked SQL and Python session with saved results. To run the cells locally, activate the environment below, install the optional packages with python -m pip install -r requirements-notebook.txt and start jupyter lab. The final exercise shows that three of the five extra hits over glossary rules came in December.

## Reproduce the release

Use a terminal in this folder with Python 3.12. The commands below are for macOS or Linux. A Windows user can run the same scripts with the virtual environment's python.exe. The database, Excel workbook, report and exported results are already included.

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
python src/intake.py --out practice
~~~

The build verifies the two project snapshots in snapshot/, creates a new SQLite database, exports tables, benchmarks the ranking, rebuilds Power BI and tests the issued workbook. The fixed PDF and Excel releases remain unchanged. The public version includes a compressed 2023–25 extract and the visible progress records for offline rebuilding. The source archives are excluded. The public source files can change. A hash mismatch stops the run. See [refresh controls](docs/Data_contract.md) before accepting new data. SQLite and the CSVs can be explored without installing Python packages.

## Source handling

The replay uses 1,050 releases drawn from a 10,196-row export. The smaller snapshot includes the fields used in the study, with contact strings removed, plus the 35 visible progress records. To reconstruct it from the original downloads, place the two files named in config/sources.json in raw/ and run python src/freeze.py. A changed source fails verification. Existing snapshot data and issued reports stay usable when the public source changes.

## Evidence trail

| Directory | Purpose |
| --- | --- |
| snapshot, config | Dated source extracts, SHA-256 manifest, 1,050 scope decisions and four reviewed revision links |
| src, sql, tests | Python pipeline, SQL schema, analytical views, capacity scenarios and regression tests |
| data | Normalized database, CSV and Parquet detail, remedy bridge and Power BI input |
| analysis | Source profile, QA gates, model comparisons, validation grid, uncertainty analysis and exceptional records |
| PowerBI | Four report pages, six model tables, Power Query and DAX |
| docs, examples | Operating procedure, investigation, proposed FMEA and CAPA, audit tests and an intake exercise |
| outputs | Management report and Excel scenario workbook |

**Scope.** There are 314 AI-assisted, analyst-classified product notices in 2023–25. The CPSC did not assign these project categories. The progress snapshot matches 12, including 11 with published overall percentages. Published units and incidents may overlap. Counting releases measures review demand. It cannot measure manufacturing defect rates, compliance, or comparative product safety.

The data come from the [U.S. Consumer Product Safety Commission](https://www.cpsc.gov/Recalls) and its [progress disclosures](https://www.cpsc.gov/Data/Monthly-Progress-Reports). This project has no affiliation with CPSC, a manufacturer or an employer. Keep raw evidence and any filled-in review logs private when preparing a public portfolio. The working example contains public recall information only.
