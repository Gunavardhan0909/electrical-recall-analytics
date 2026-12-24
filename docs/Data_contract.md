# Data contract and model notes

## Source register

Release date 24 December 2026. Exact file hashes and original download addresses are in [sources.json](../config/sources.json). Original archives remain outside Git. The public snapshot selects relevant fields and omits contact strings. This document paraphrases the public notices. Source text in the exported records is attributable to CPSC.

| Source | Evidence used | Limitation |
| --- | --- | --- |
| [CPSC recalls](https://www.cpsc.gov/Recalls) | All recalls CSV, 10,196 source records. Announcement date selects 1 Jan 2023 through 31 Dec 2025 | Historical pages may be updated. The file does not reconstruct exactly what a reader saw on each day |
| [CPSC progress reports](https://www.cpsc.gov/Data/Monthly-Progress-Reports) | Visible table in November 2026 workbook, dated 23 Nov 2026. Rows 4–38 | Single cumulative position. The two hidden sheets are excluded. Availability varies. No reliable common elapsed-time comparison |
| [Cosori 23-130](https://www.cpsc.gov/Recalls/2023/Two-Million-COSORI-Air-Fryers-Recalled-by-Atekcity-Due-to-Fire-and-Burn-Hazards) and [Secura 23-794](https://www.cpsc.gov/Recalls/2023/Secura-Recalls-Air-Fryers-Due-to-Fire-and-Burn-Hazards-Recall-Alert) | Similar wire overheating language, different announcements and remedy options | No common factory, process defect or supplier inferred |
| [Yoto 24-190](https://www.cpsc.gov/Recalls/2024/Yoto-Recalls-Yoto-Mini-Speakers-for-Children-Due-to-Burn-and-Fire-Hazards) and [Yoto 25-065](https://www.cpsc.gov/Recalls/2025/Yoto-Reannounces-Recall-of-Yoto-Mini-Speakers-for-Children-Due-to-Burn-and-Fire-Hazards-New-Full-Battery-Replacement-Kit-Now-Available) | Reannouncement and remedy revision for the same speaker | Counts may be cumulative |
| [Yoto manufacturer notice](https://us.yotoplay.com/recall) | Confirms replacement kit eligibility includes prior cable recipients | Manufacturer statement used for case context only |
| [ISO quality management guidance](https://www.iso.org/cms/live/live/en/sites/isoorg/home/insights-news/resources/iso-9001-explained.html) | Process and evidence concepts for a practice review | No certification conclusion or reproduction of standard text |

## Selection rule

The unit is an announcement, including a reannouncement. An AI-assisted review of product names and selected heading, description and hazard evidence produced config/scope_review.csv. Original names are preserved as product_check. A changed name requires re-review. This classification is judgmental. An independent reviewer has not adjudicated it. Full product material can clarify borderline cases before operational use.

- **Power and charging** includes batteries, chargers, generation, power storage, cords and distribution equipment.
- **Home and climate** covers heating, ventilation, laundry, cleaning, home furnishings and related controls.
- **Kitchen** covers cooking, food preparation and refrigeration. **Lighting** covers lamps, luminaires and related controls.
- **Mobility** includes electrically driven vehicles and mixed releases with documented electric variants. **Tools and equipment** includes powered tools, fitness equipment and office machines.
- **Personal electronics** includes devices, personal care appliances, electronic locks, detectors, speakers and electronic accessories. **Toys and children** includes powered play products, light-up novelties and battery-equipped child products.
- The default outside class covers unpowered products, passive replacement parts and products lacking sufficient evidence of electrical function. A powered assembly can remain in scope even when its stated hazard is mechanical. A generator is included for its electrical output. A mixed kit with a battery attachment or an electrical subsystem in otherwise conventional equipment can be a boundary case.
- The individual ID decisions in the CSV resolve overlaps, including product types inferred from familiar models. Fourteen mixed or component records are flagged for sensitivity, not a census of every potentially debatable classification. Run the analysis with decision = 'powered product' to exclude those 14. The narrow scope yields 300 notices and 149 heat flags. Before accepting this rule, have a second reviewer inspect every boundary case plus a random sample of other positives and negatives.

## Physical model and keys

| Relation or view | Grain and fields | Use |
| --- | --- | --- |
| family | family, controlled text primary key | Eight product categories plus Outside |
| notice | notice_id, text primary key. source_record, 1-based data record excluding header. published, ISO date text. year, calendar integer | One row per release. Use source_record with the frozen CSV, even when text contains line breaks |
| notice text | product, heading, description, hazard, origin, units_text, incident_text, remedy_text | Cleaned source fields. Empty text indicates missing source text. No estimated quantities are summed |
| notice classification | family, decision, in_scope, heat_fire, alert_only, shock, ingestion, battery_ingestion, followup | Decision is the recorded scope basis. Boolean flags use integers 0 and 1 |
| remedy | primary key (notice_id, action) | One row per comma-separated option. A missing code produces no entry. Narrative is retained |
| revision | notice_id, earlier_id, link_type, evidence | Reviewed newer-to-earlier one-step link. No chains in this release. Use recursive groups before a multi-level refresh |
| progress | notice_id, mpr_date, affected, at_factory, at_distributor, at_retail, at_consumer, corrected, consumer_pct, total_pct, as_of | All visible records, whole unit counts, percentages stored as fractions. Null means unavailable |
| score | notice_id, literal, glossary, full_text, score, threshold, model, combined | One row for every 2024 or 2025 notice. Model and keyword flags are independent of final labels |
| scoped | Included notice plus linked_group, link_type, actions, progress_status | Single row after enrichment. An unlinked notice uses its own ID. A grouped count remains provisional |
| annual and pareto | Year totals and family totals with cumulative_heat_share | Sort by heat count then family to make tie ordering deterministic |
| mpr_match and coverage | All 35 progress records with match_state and gaps, then scoped counts by year and status | count_gap is corrected less four channel counts. rate_gap is corrected / affected less published total_pct |
| review_queue and weekly_order | ID, outcome, week_start, four rank columns | outcome refers only to the uncapped combined model. Rank positions govern capacity tests |
| capacity_curve | Calendar year and weekly cap k from 1 to 15 | used_slots sums the smaller of each week's arrivals and k. Relevant deferred equals relevant less assisted_hits |

**Monthly disclosure rules.** Match by exact ID. Validate published dates where both exist. Do not derive consumer percentages from total affected. Only six scoped cases have count pairs. All six reconcile the channel sum to corrected. The largest absolute gap between recomputed and published overall percentage is 0.4212 percentage points at ID 23-238. Retain the disclosed value and flag the difference for review. It may reflect rounding or a different operational denominator. There are 302 unmatched scoped notices and one matched blank rate. The 11 reported total percentages include a zero. Do not impute the other 303 values or report a portfolio correction average.

## Text signals

Inspect the exact expressions in src/build.py. Heat or fire searches the hazard field for fire, overheating, ignition or thermal runaway. The alert-only exclusion catches IDs 25-322, 25-095, 24-236 and 24-158. A burn alone does not qualify. Shock uses shock and electrocution wording. Ingestion looks for ingest or swallow variants. Battery ingestion requires an additional battery reference in the same field. These are text co-occurrences and can miss synonyms. Follow-up uses expansion and reannouncement language in the heading. A candidate becomes a revision link only when supported by the product, chronology and description.

## Statistical model and safeguards

1. Train a character TF–IDF representation on the product name, heading and hazard of the 323 notices in 2023. Use word-boundary character lengths 3–5, document frequency of at least two and sublinear term frequency. Fit class-balanced logistic regression with C = 5, liblinear and seed 71. The continuous score ranks resemblance to the project labels. It is uncalibrated for product relevance and does not measure safety risk.
2. Evaluate 101 cutoffs in increments of 0.01 on the 305 notices in 2024. Choose the highest cutoff with sensitivity at least 95%. At 0.10, 95 of 98 are caught. Keep the 2023 fit for the 2025 evaluation. Do not train on year, ID, label, product family, progress or remedy. The later-year material was available during scope design. Full-text and capacity experiments are exploratory.
3. Compare literal matches, a larger short-text glossary, the threshold model, the union of that model and short glossary, and the glossary extended to the description. The union added no positives over the threshold model. Test average precision of the continuous score is 0.893. Removing exact training product-name repeats leaves 421 rows and the same 137 of 138 hits for the union. This does not exclude related products with different names.
4. For the uncapped tests, TP means relevant and flagged. Sensitivity = TP / relevant. Precision = TP / flagged. Share = flagged / all. The lo and hi fields are approximate 95% Wilson bounds on sensitivity, treating labels as fixed. They do not account for review disagreement. analysis/test_exceptions.csv covers errors of the uncapped union. analysis/rule_misses.csv covers the full-text glossary. analysis/deferred.csv covers weekly ranking at six slots.
5. For weekly ordering, partition by announcement year and Monday of publication week. New Year weeks are split. FIFO sorts by date and ID. Rules puts full-text matches first, then date and ID. Model sorts by score descending, then date and ID. Assisted puts full-text matches first, then score descending, then date and ID. The exercise assumes a complete weekly batch and no carry-over. Explicitly assign overflow elsewhere. First-batch coverage = sum of relevant records at ranks at most k / all relevant records. It cannot measure time to completion.
6. The paired bootstrap draws 51 active weeks with replacement 10,000 times using seed 119. Each draw keeps both strategies on the same sampled weeks. Compute total hit differences against date order, rules and model. The 2.5th and 97.5th percentiles are sensitivity ranges. Weeks may be correlated and future product mix can drift. Additional time and cost require direct measurement.

## Excel mapping and release controls

Rows are values taken from the matching analysis exports in their current order. Headers use friendlier wording. Excel recalculates the coverage curves from per-notice ranks. It does not refit the model.

| Excel cells | CSV source and column order |
| --- | --- |
| Notices B7:I320 | scoped.csv → notice_id, year, family, heat_fire, shock, battery_ingestion, followup, progress_status |
| Queue B7:K428 | weekly_order.csv, year 2025 → notice_id, week_start, in_scope, heat_fire, fifo_rank, rules_rank, model_rank, assisted_rank, full_text, score |
| Progress B7:G18 | mpr_match.csv, Matched → notice_id, affected, corrected, consumer_pct, total_pct, rate_gap multiplied by 100. Preserve nulls |
| Checks D7:D16 | Independently verified control figures for this release. Do not change them to hide a failure |

**Change procedure.** Copy the project into a new version directory. Archive the original. Obtain a fresh source with a dated manifest. Inspect changes to headers, old records and IDs. Separate new rows and review their scope. Preserve the original holdout, lock rules before any new evaluation, and compare fresh decisions with blinded reviewers. Update window, schema expectations, fixed controls, Excel ranges, report labels and tests as one reviewed change. Run the full suite in the new folder. Publish the new folder only after its owner signs off. Restore the last known-good folder after a failed release. Do not put filled review logs, internal records or private contact data in Git.

For a non-destructive demonstration use python src/intake.py --input my_batch.csv --out review_run_01 with a complete new CPSC-format weekly CSV. Use another output directory for each run. The script refuses to overwrite an existing directory. Inspect quarantine.csv before relying on any rank. It separates malformed or duplicate records and marks known historical IDs. It does not merge new records into the frozen history. Check changes against prior batches manually.
