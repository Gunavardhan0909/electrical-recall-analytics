# What changed in specialist scheduling?

[Initial intake and SQL](https://github.com/Gunavardhan0909/electrical-recall-analytics/tree/f690ebe) → [Capacity model](https://github.com/Gunavardhan0909/electrical-recall-analytics/tree/3f41375) → [Review procedure](https://github.com/Gunavardhan0909/electrical-recall-analytics/tree/b128639) → [Guarded Power BI measures](https://github.com/Gunavardhan0909/electrical-recall-analytics/tree/42ffd19)

The first version built an intake pipeline. Capacity testing found that assisted ranking reached 133 of 138 relevant notices in the first weekly batches at six slots. The report then gained checks for misleading totals across independent scenarios. This release asks who changed places.

## v2.0 · Follow individual cases

**Seven in, two out.** Assisted ranking gained seven relevant notices over glossary rules and displaced two. In the weeks beginning February 17 and July 21, notices 25-143 and 25-398 respectively fell to seventh place. Both appear in [the five deferred cases](analysis/deferred.csv). Give a named reviewer the full overflow list, including cases where the two methods disagree. Every notice still needs an initial human safety review.

At six weekly slots, only four weeks improved on total relevant hits and none worsened, yet the individual losses still matter. Removing the best week reduces the net gain from five to three. At three slots one week worsened. At fourteen slots both rankings reached all relevant notices.

[SQL](sql/lift.sql) pairs selections on the same weekly population. [Python](src/lift.py) resamples the 51 complete groups of observations by week, with replacement, 5,000 times per capacity. Every resample keeps both rankings together and recomputes the total relevant denominator. The six-slot difference is 3.62 percentage points. The central 95% of simulated differences spans 0.68 to 7.63 points.

This descriptive interval treats active weeks as exchangeable. It cannot capture unobserved future product mixes, adjudication errors, serial dependence or the choice of a favored capacity after viewing the results. [All 15 comparisons](analysis/paired_lift.csv) are retained. Use **python run.py** in the configured environment to reproduce them.

## v2.1 · Test the definition with two people

[The paired analysis](https://github.com/Gunavardhan0909/electrical-recall-analytics/tree/72b8718) relies on historical project labels. A person could disagree with the scope decision even if the SQL and ranking are correct.

The [review pilot](review_pilot/README.md) prepares two independently ordered files for each of two disjoint batches. It rejects incomplete worksheets and measures agreement and review time. The scoring program has passed synthetic checks. Real reviewers have yet to run the exercise. No result from this step is included in the reported 2025 performance.
