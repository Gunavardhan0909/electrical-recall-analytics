# Open and validate the Power BI project

Extract the whole ZIP first. Keep Recall.pbip, Recall.Report and Recall.SemanticModel together. The Excel scenario workbook provides the Mac analysis. The native Power BI project targets Power BI Desktop for Windows.

1. Open Recall.pbip in a current Desktop installation with Power BI project and PBIR support. If the installed build offers these as preview options, enable the applicable options and restart Desktop. Use the project file, not the individual JSON files.
2. Select Refresh. Each model partition decodes the compressed snapshot embedded in its Power Query M expression. No credentials or paths are required. Inspect the six tables and four relationships in Model view. The disconnected Curve table contains alternative weekly limits for the full 2025 population.
3. Check the four pages below at their initial filter settings. The historical slot limit on the cards is fixed at six. Each scenario row on page three uses its own cap. Do not add scenario rows together. On page four use individual percentages at ID level only.
4. To refresh the embedded source from SQLite, close Desktop, preserve any report edits in a separate copy, then run python src/bi.py from the project root. The generator overwrites its managed report and model files. Reopen, refresh, check these figures and save. Do not publish company data from this study.

| Page | What to check |
| --- | --- |
| 01 Electrical recalls | 1,050 total, 314 in scope, 154 heat or fire and 28 battery ingestion. Click a family and verify the other visuals respond |
| 02 Specialist review | 138 relevant. Date order 93, glossary 128, assisted 133. Find week 2025-07-21 and the two deferred relevant IDs |
| 03 Weekly capacity | 285 used at six slots. Five relevant cases deferred. At seven the table shows 322 used and two deferred |
| 04 Corrective action | 12 matched, 11 nonblank total rates, 6 corrected counts, 3.5% coverage. A blank rate remains blank |

The model imports Notices, Pilot, Progress, Updates and Actions by release ID. Notices is the one side of the relationships and filters the other tables. Curve is independent. Measures.dax is a readable query with the same measures for inspection. The underlying data are in data/bi_snapshot.json. The generator uses TMSL model.bim and separate PBIR page and visual definitions.

**Verification status.** The automated check decodes every partition, compares the payload with the JSON snapshot, verifies relationship keys, counts four pages and 28 visuals, checks visual field references and canvas bounds. Power BI Desktop was unavailable in the build environment. Native rendering, DAX evaluation, filtering and refresh require the acceptance checks above. No PBIX or live service report is claimed.

[Microsoft project format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) · [Semantic model format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset)
