# Can two reviewers apply the same rule?

This is an unrun student pilot using public historical notices. The software prepares two worksheets with independent row order. It hides the project labels, model scores and ranks. Reviewers must work independently and avoid consulting the labels or answer files.

1. From the repository root run **python review_pilot/review.py prepare 2025-06-02**. The 16 cases per reviewer are saved under review_pilot/local/2025-06-02. Keep completed sheets private. A repeated preparation cannot overwrite work.
2. Give each reviewer their own file and the [selection rule](../docs/Data_contract.md#selection-rule). Import the ID as text. For each row enter **in** or **out**, a short evidence phrase and positive elapsed seconds. Keep the original headers and CSV format. These exercises have no impact on a live safety queue.
3. Run **python review_pilot/review.py score 2025-06-02**. Compare raw agreement, Cohen’s kappa, median review times and disputed IDs. Kappa adjusts for expected agreement from each reviewer’s marginal counts. A constant shared answer gives an undefined kappa. Agreement alone does not show accuracy.
4. Resolve every disagreement with a third reader and the source release. Record the evidence, ambiguity, amended instruction, owner and date. Freeze the instruction before viewing the second batch.
5. Repeat the two commands with **2025-12-15** for 15 different records. Keep a record of errors missed by both reviewers. Review any unresolved case before using the labels. Different case mixes and small samples limit comparisons. Further testing on fresh releases would be necessary.

The tests use blank worksheets and tiny artificial decisions to verify the program. No reviewer outcomes, time savings or employee participation have been inferred. Do not commit identifying details or completed worksheets.
