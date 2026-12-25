# Verification record

Release 1 · 24 December 2026 · Independent technical checks

| Item | Result |
| --- | --- |
| Source inputs | Two SHA-256 digests verified. Review register matched 1,050 IDs and the original product names |
| Pipeline | 15 checks passed in analysis/qa.csv. Ten tests passed in tests/test_release.py including negative fixtures, migration and report checks. Three more tests verify the capacity calculations and model definitions in tests/test_capacity.py |
| Excel | Saved workbook reopened in the spreadsheet calculation engine. Weekly limits 4, 6, 7, 12 and 15 returned assisted hits 121, 133, 136, 138 and 138. The default is 6. All 15 cached scenario rows matched SQL. Formula and worksheet order checks passed. Native Microsoft Excel was not launched |
| Power BI | Four pages, 28 visuals and six imported tables. Embedded data, relationship references, visual fields and page bounds checked. Native Power BI Desktop refresh and rendering pending |
| Python lab | All seven code cells executed in sequence against SQLite. Two charts rendered. Notebook outputs retained |
| Intake exercise | Historical week beginning 21 July 2025 returned 14 rows pending review and zero malformed rows. Separate malformed and duplicate fixtures went to quarantine |
| PDF | Five pages rendered and inspected. The linked notices establish public evidence only |

To repeat the data and integration checks, run python run.py from the project root. The analytical pipeline rebuilds SQL, CSV, Parquet and Power BI definitions. It leaves the issued Excel, PDF and saved notebook outputs intact. Refreshing a later release requires review of those outputs and their control totals. This record is not a customer acceptance, independent classification review or operational audit.
