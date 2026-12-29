-- Preserve a partial ISO week at either end of the release year.
WITH paired AS (
 SELECT notice_id,week_start,in_scope,
        CASE WHEN rules_rank<=:k THEN 1 ELSE 0 END AS rule_read,
        CASE WHEN assisted_rank<=:k THEN 1 ELSE 0 END AS model_read
 FROM weekly_order WHERE year=2025
)
SELECT week_start,COUNT(*) AS releases,SUM(in_scope) AS eligible,
       SUM(rule_read) AS rule_used,SUM(model_read) AS model_used,
       SUM(in_scope*rule_read) AS rule_hits,SUM(in_scope*model_read) AS assisted_hits,
       SUM(in_scope*model_read*(1-rule_read)) AS gained,
       SUM(in_scope*rule_read*(1-model_read)) AS lost
FROM paired GROUP BY week_start ORDER BY week_start;
