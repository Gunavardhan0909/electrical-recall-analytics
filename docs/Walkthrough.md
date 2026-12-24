# From a recall listing to a quality decision

This is a self-study guide for the delivered release. Phases 1–10 and 16–18 contain executed analysis. Phases 11–15 combine documented findings with proposed quality activities. Phases 19–20 describe a decision and gates for a future implementation. There was no factory visit, client engagement or live rollout.

## 1. Select the evidence

Open the [CPSC listing](https://www.cpsc.gov/Recalls) and distinguish recalls from product safety warnings. The release uses the recall download. In the original raw/recalls_recall_listing.csv or the bundled snapshot/window.csv.gz, find 26-011. Its date is 9 October 2025. Filtering by the ID prefix would assign the wrong year. Pull whole calendar years so partial 2026 activity cannot distort annual comparisons.

The second source is the [CPSC progress workbook](https://www.cpsc.gov/Data/Monthly-Progress-Reports). Read its first two notes. The visible table describes a cumulative position as of 23 November 2026. A case page and a manufacturer's own notice supply context for a remedy change. Source links and limitations are in Data_contract.md.

## 2. Write the charter and agree on a decision

The hypothetical sponsor is a quality manager. The intake analyst owns completeness, the quality engineer owns specialist review and the independent reviewer owns checks. The decision is whether a glossary or a statistical ranking justifies a pilot at a fixed workload. Count relevant notices reached in each first weekly batch divided by all relevant notices, with the same slots for each method. The exercise uses six slots and 30 minutes each as editable planning assumptions. Every release still requires a separate initial human screen. A missed urgent escalation takes precedence over throughput.

Acceptance for the study requires a traceable record for all 1,050 in-window IDs, no lost remedy options, an explainable baseline, a later-period comparison and a list of every deferred relevant case. Acceptance for deployment requires new data and the pilot controls in Quality_playbook.md.

## 3. Preserve the source files

For the public version run python run.py to check the bundled extracts. To reconstruct from the exact original files, run python src/freeze.py from the project root. Read config/sources.json. The script compares the bytes of each download with its expected SHA-256. It tries the recorded public URL if the file is missing. A changed response is set aside as a candidate. Never silently replace the baseline. Keep the source and derived data in different folders. Use a new versioned folder for the next period.

## 4. Profile before cleaning

Read analysis/profile.csv. It covers each selected source column for the 1,050 rows in the window. In the original full export the manufacturer field was blank 729 times within this window. The reduced snapshot omits that field. A ranking by manufacturer would exclude most records and could confuse importers with producers. The heading has 1,049 distinct values, so it cannot be the key. Four unit fields are blank and three structured remedy fields are blank. Read the narrative when a code is missing.

## 5. Clean records without changing their meaning

Inspect census() in src/build.py. It parses long English dates, keeps the original record position, removes markup, decodes HTML entities and collapses whitespace. It normalizes 501 descriptions and 136 hazard fields. Notice numbers remain text. Do not strip punctuation from product identifiers. Incident and unit statements remain prose because geography, estimates and repeated announcements vary. No absent quantities become zero.

## 6. Define and label the population

Read config/scope_review.csv. Match one decision per ID and require the original product to agree. Select products using power, storing or transmitting electricity, or containing an identified electrical component. Include non-electrical failure modes in those products. Review ambiguous equipment using the description. Hold uncertain or passive items outside the main count. Fourteen mixed or component records are explicitly marked for a narrower sensitivity check.

Open 25-218 in data/notices.csv. The longer description supplies the electric drive clue. Review 25-408 separately. Magnets in a smart diffuser cover create an ingestion hazard without a battery mention. These examples explain why product selection and hazard tagging are separate steps.

## 7. Design the relationships

Read sql/01_schema.sql. Notice is the one-row-per-release fact. Family provides the product grouping. Remedy holds one row per ID and action. Revision points from a newer release to an earlier one. Score holds the benchmark output. Progress retains all 35 public rows, including unmatched rows. Lookup happens through a left join. A foreign key on the entire progress file would incorrectly discard other years.

Write out how many rows a notice with three remedies creates in a joined table. Count distinct IDs when the question asks for notices. Use the action table when it asks about offered options.

## 8. Migrate the evidence into SQL

Run python src/build.py. It creates a temporary SQLite database, enables foreign keys, inserts the reviewed frames in dependency order inside a transaction, creates the views and runs gates before replacing data/quality.sqlite. A failed load leaves the previous database available. CSV exports support inspection. The typed Parquet file is suitable for Python analytics. For distribution, keep all files from one successful release together.

## 9. Reconcile the migration

Open analysis/qa.csv and run python -m unittest discover -s tests -v after the full build. Verify 15 gates and 10 tests. The negative fixtures use duplicate IDs, malformed dates, invalid references and bad keys. Inspect the exception before accepting any future change to expected totals. The test suite compares SQLite to Parquet and every one of the 15 Excel capacity rows to SQL. It also checks the Power BI payload and visual bindings.

## 10. Explore in SQL

Run python src/queries.py. If a SQLite client is installed, open data/quality.sqlite and run sql/04_investigate.sql directly. Start with annual and pareto. Heat or fire flags rose by 14 while total scoped notices rose by 60. Divide each year's heat flags by that year's scoped count. Workload and mix tell different stories.

Power and charging plus home and climate produce 82 of 154 heat flags. Check five notices with both heat and shock before combining any counts. Of 314 scoped notices, 313 have coded remedy options. Thirty-four have more than one. Across all 1,050 records the bridge has 1,145 rows.

## 11. Investigate a repeated failure mode

Use the air-fryer query. Read the four hazards in context. Two mention a wire connection. Another describes overheating and damage to handles or door glass. The remaining release describes a basket connector breaking. Grouping by appliance alone hides those differences. Trace the two similar notices to their public pages, then follow the evidence request and cause map in Quality_playbook.md. Leave the manufacturing cause open until tests resolve it.

## 12. Evaluate process risks

Open docs/FMEA.csv. Multiply severity, occurrence and detection for each row. The ratings are workshop assumptions. A higher detection score means a gap is harder to detect. Discuss which controls address severity versus chances of detection. Treat high severity as an escalation trigger even for a lower overall score. No residual rating is valid before a trial.

## 13. Map the workflow

Draw two lanes on paper. In the date-order benchmark, the coordinator passes the next six IDs to engineering. In the proposed process, every notice receives an initial human screen, urgent cases bypass ranking, and ordinary cases enter a scheduled batch with an overflow owner. Compare dates and handoffs. The benchmark is a constructed comparator. It makes no assertion about how CPSC or any company works.

## 14. Open corrective actions

Inspect config/links.csv. Earlier ID 24-190 offered a cable. Later ID 25-065 offered a battery kit. Record a new version and identify closed cases that require another review. Enter the owner, due week, evidence and effectiveness check in docs/CAPA.csv. Keep the actions proposed until there is proof. Read the eight-discipline example in Quality_playbook.md.

## 15. Test the controls

Use docs/Audit_checklist.csv. Trace one null progress rate, one published zero, one multi-remedy notice, one revision and all five deferred cases. Document the expected evidence and the actual observation separately. A data reconciliation is not an ISO certification audit. Review the applicable standard and site procedure with the authorized auditor before any compliance conclusion.

## 16. Establish the metrics and model

Run python src/pilot.py after the database build. Review analysis/benchmark.csv, validation_grid.csv and paired_bootstrap.csv. The score combines text patterns learned in 2023. The highest hundredth cutoff meeting 95% coverage in 2024 was 0.10. It returned 137 of 138 eligible records in 2025, but 234 flagged releases were outside scope. A high hit rate alone is an incomplete business case.

Compare the shorter glossary with the one that adds the description. Then inspect weekly ranks, which use continuous scores and no cutoff. The 0.10 threshold belongs only to the uncapped model test. A method can find a case and still push it beyond a weekly limit.

## 17. Build and check the reports

In outputs/Recall_Review.xlsx change Dashboard C7 to 4, 6 and 7. You should see 121, 133 and 136 assisted hits. At 6, change F7 from 30 to 45. Total first-review hours should increase from 142.5 to 213.75 with the same hits. Restore 30. Open Checks and confirm ten PASS entries.

On Windows use PowerBI/README.md. Compare the four report pages with SQL. Try filtering a family on the first page and tracing its IDs on the second. Power BI uses imported tables. Workbook changes do not propagate to it.

## 18. Run the exercise and evaluate the trade-off

Run python src/intake.py --out practice once per new directory. Use practice/review.csv to decide which cases you would escalate before you look at the answer key. The week of 21 July 2025 has 14 notices. Compare the first six with the SQL query. LED gloves 25-398 ranked seventh and a smart diffuser 25-408 ranked twelfth. Both need an overflow decision. Ask why the score is not a safety assessment.

Check analysis/weekly_pilot.csv. Demand exceeded six notices in 37 of 51 active weeks. Two weeks contained more than six relevant notices, so even perfect ordering could not ensure full coverage at that cap. One more slot reached three additional relevant cases for 37 more first reviews. A week-by-week comparison favors the model over full-text rules in four weeks, with 47 ties. Inspect weekly variation before approving maintenance cost.

## 19. Prepare a controlled rollout

Use the eight-week plan in the playbook. Assign owners, record run IDs and preserve review history. Collect timestamps, overrides, duplicate decisions and actual time per review. Inspect changes in source format and the mix of products. Pause the model if existing control totals fail or if any urgent escalation lacks an owner. A new year of labels requires a new, versioned validation set.

## 20. Present the decision and hand off

Give a five-minute briefing. Explain the need, the denominator, the strongest baseline, a case that defeated the model and the cost of adding capacity. Show the five deferred IDs. Recommend a rules-first pilot with the model running alongside it. Report the lack of operational outcome data. The PDF is the decision record, the workbook tests the assumptions and the database makes each result traceable.

**An accurate portfolio description**  
Built a reproducible Python and SQL workflow for 1,050 U.S. recall notices. Compared four review strategies in Excel and a Power BI project. In a historical simulation with six specialist slots per week, glossary and model ranking reached 133 of 138 relevant notices, compared with 128 for glossary rules alone.
