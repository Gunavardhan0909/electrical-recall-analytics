# Quality review playbook

**QI-01 · Student design, revision 1 · Proposed for evaluation**  
No organization has adopted this procedure. It covers the routing of public notices to reviewers. It neither determines regulatory reporting obligations nor gives product-use instructions.

## Work instruction for each release

| Step | Responsible role | Action and retained evidence |
| --- | --- | --- |
| Intake | Coordinator | Save dated source, hash and record count. Assign one case ID per notice. Record receipt time and confirm every row is in the register or exception file. |
| Immediate screen | Designated safety reviewer | Read each notice at intake. Route potential urgent hazards through the site's approved escalation process without waiting for the weekly queue. Record the decision, time and named owner. |
| Data control | Data steward | Review missing fields and duplicate IDs. Inspect older versions before merging. Preserve obsolete evidence with dates and rationale. If the feed fails, stop automated ranking and use the last verified register plus manual intake. |
| Scheduling | Analyst | Run the batch only after urgent cases are addressed. Retain both rules-only and assisted ranks. Identify capacity, assign specialists and send every overflow case to a named second reviewer. |
| Investigation | Quality engineer | Identify the component, potential harm, evidence gaps and similar products. Obtain engineering approval before any testing. Record confirmed findings separately from hypotheses. |
| Corrective action | Process owner | Document correction, causal evidence, systemic action, owner, due date and effect measure. Assess similar products and earlier closures if a remedy changed. |
| Verification | Independent reviewer | Check objective evidence after the review interval. Reopen ineffective actions. Record a dated disposition with the version of the source and rule used. |

**Benchmark flow.** Release received → uniform safety screen → date and ID sequence → first available weekly slots → remainder sent to follow-up.  
**Proposed flow.** Release received → human safety screen and immediate escalation as needed → validate evidence → compare with earlier remedies → rank routine specialist cases → issue a second-review list → verify disposition and closure. Explicit ownership of the remainder matters because 37 active weeks in the 2025 replay exceeded six incoming notices.

## Investigation A. Why did the first screen miss 25-218?

The event is an observed miss in the retrospective text test. The questions below concern the screening workflow.

| Why | Answer | Reproducible evidence |
| --- | --- | --- |
| Why was the ATV absent from the threshold queue? | The model score was about 0.061 and no short-text keyword matched. | review_queue and 0.10 cutoff |
| Why did the short glossary find no power cue? | Product, heading and hazard discuss the ATV and mechanical injuries without a glossary trigger. | Compare those three columns with the expression in screen.py |
| Why was a direct electric-power clue lost? | The product description contains the electric drive detail. | data/notices.csv, ID 25-218 |
| Why did the benchmark not read that field? | The short-text feature set deliberately omitted long descriptions. | src/screen.py, text definition |
| Why could the omission matter operationally? | A workflow using only the flag would have no second decision for that case. | Design risk under a hypothetical automatic exclusion rule |

The demonstrable cause of this glossary miss is field selection. The full-text glossary caught it. This single example does not explain every model error. The full-text glossary still missed 18 eligible cases in 2025. Require a human disposition for negatives and independently monitor the false-negative list.

## Investigation B. Two reported wire connection failures

The 23-130 and 23-794 notices identify a similar overheating mechanism. The linked sources in Data_contract.md do not establish a shared manufacturing cause. The following fishbone categories organize evidence requests for a qualified investigation. No tests have been performed.

| Cause branch | Plausible explanation to examine | Evidence that could support or weaken it |
| --- | --- | --- |
| Material | Terminal or conductor variation | Approved specifications, lot certificates, returned part identification and unaffected lots |
| Equipment | Tool condition or setup variation | Tool history, maintenance and process readings by date and work center |
| Method | Connection or routing instruction changed | Effective work instruction, revision date, production traveler and change approval |
| People | Unclear training on a revised operation | Qualification records, training dates and a supervised observation |
| Measurement | Inspection did not discriminate between acceptable and suspect parts | Calibration, measurement system study and blinded rechecks |
| Environment | Operating or storage conditions differ across groups | Use histories and environmental records matched to comparable products |

Request a serial-to-lot crosswalk. Compare returned and unaffected units from the same model, period and production conditions. Define acceptance criteria from the approved specification before examining outcomes. Separate physical failure, escape from detection and systemic control gaps. If no traceable units or specifications are available, classify the manufacturing cause as unresolved. No supplier action should be based only on similar public wording.

## Investigation C. An eight-discipline response to the Yoto revision

| Discipline | Work product |
| --- | --- |
| D1 Team | Proposed quality lead, service representative, product engineer, data steward and independent verifier |
| D2 Problem | A record coded Repair can retain the same code when the actual remedy changes. Compare 24-190 and 25-065. |
| D3 Interim containment | Queue earlier cable-only dispositions for review and withhold administrative closure pending confirmation. |
| D4 Cause | The controlled category alone cannot distinguish a cable from a battery kit. This is a demonstrated information gap. Its effect on any real case is unknown. |
| D5 Corrective design | Store release ID, preceding ID, effective date, remedy narrative and version reviewed. Require a reason for closing a superseded case. |
| D6 Verify and implement | Exercise the paired notices on a test register. Confirm the new row opens a review without erasing the prior record. Implementation remains proposed. |
| D7 Prevent recurrence | Test all eight update cues and review unlinked announcements for earlier releases beyond the study window. Add a regression check for unchanged remedy codes. |
| D8 Close and share | Seek evidence of reviewer acknowledgement, independent verification and no stale closures during the pilot. Keep the action open until those records exist. |

## Risk assessment and control log

Use FMEA.csv to prepare a team discussion. The illustrative five-point ratings are judgments, not observed probabilities. Severity ranges from minor administrative rework (1) to a potentially serious safety escalation gap (5). Occurrence ranges from rare (1) to frequent (5). Detection ranges from likely caught before use (1) to unlikely caught (5). Multiply the three as a discussion aid. Review every severity 5 issue regardless of the product of the scores. Do not lower a score until the action has demonstrated effectiveness.

Use CAPA.csv for owners, target weeks and verification. Log actual evidence in a controlled copy. Leave dates, owner names and approvals blank until assigned. For audit practice, use Audit_checklist.csv and sample all five overflow cases plus all eight update cues. Keep findings on evidence quality distinct from observations about potential product defects.

## Pilot and governance

**Preparation.** The quality lead approves the scope, workload assumption and override process. Two reviewers independently label the 14 cases in examples/July21 before seeing the reference decisions. Compare disagreement reasons. Preserve new adjudications separately from the historical reference. A suggested 30-minute facilitation session spends five minutes on the objective, ten on the cases, ten on disagreements and five assigning actions.

**Weeks 1–4.** The glossary orders routine work. Record what the assisted ranking would have done with the same available slots. Retain final adjudications independently of the score. Review exceptions daily. Report weekly counts and the number of active hours, including overflow. Any urgent unassigned case or failed intake reconciliation triggers manual handling and immediate review by the quality lead.

**Weeks 5–8.** An independent reviewer samples completed dispositions, reviews all misses and overrides, and confirms current remedy versions. Evaluate the measures below. Extend the pilot if too few cases are available. Do not infer effectiveness from a small perfect sample. Maintain access controls and apply the host organization's record retention procedure before using operational data.

| Proposed KPI | Numerator / denominator | Decision and owner |
| --- | --- | --- |
| Human disposition completeness | Reviewed plus documented manual exceptions / all receipts | Require 100% with final decisions before closing a batch. Coordinator resolves gaps. |
| First-batch coverage | Relevant in first k / all adjudicated relevant cases | Target at least 95% over the pilot. Analyst also reports counts and per-week misses. |
| Urgent gaps | Unassigned urgent cases | Require zero. A single gap triggers immediate escalation. |
| Remedy accuracy | Decisions using current remedy / decisions sampled with revisions | Require all reviewed decisions current. Reopen outdated cases. |
| Incremental value | Additional paired hits and actual reviewer hours compared with rules alone | Manager requires a documented positive value after maintenance effort. Retain the simpler process if no added value is shown. |
| Drift | Current fraction of notices in scope versus the 2025 benchmark of 138/422 | Assess large shifts with product mix and independent review. Revalidate after label, source or rule changes. |

A denominator of zero is unavailable. Report counts beside each ratio. Compare equal weeks and slot limits. Neither reviewed hours nor corrective effectiveness can be inferred from the release date. Store these as new operational fields in a controlled environment.

**Approval record.** The proposed pilot has no named approver, live data or completion date. The only completed work here is the public-data study, prototype, documented exception review and technical tests.
