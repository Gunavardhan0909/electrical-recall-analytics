CREATE VIEW scoped AS
SELECT n.*,coalesce(r.earlier_id,n.notice_id) AS linked_group,r.link_type,
 (SELECT group_concat(action,', ') FROM remedy AS a WHERE a.notice_id=n.notice_id) AS actions,
 CASE WHEN p.notice_id IS NULL THEN 'No match' WHEN p.total_pct IS NULL THEN 'Blank rate' ELSE 'Reported' END AS progress_status
FROM notice AS n LEFT JOIN revision r USING(notice_id) LEFT JOIN progress p USING(notice_id) WHERE n.in_scope=1;
CREATE VIEW annual AS
SELECT year,count(*) AS all_notices,sum(in_scope) AS scoped,round(avg(in_scope),6) AS scope_share,
 sum(in_scope*heat_fire) AS heat_fire,sum(in_scope*shock) AS shock,sum(in_scope*ingestion) AS ingestion,
 sum(in_scope*battery_ingestion) AS battery_ingestion,sum(in_scope*followup) AS followups FROM notice GROUP BY year ORDER BY year;
CREATE VIEW pareto AS
WITH g AS (SELECT family,count(*) AS notices,sum(heat_fire) AS heat_fire,sum(shock) AS shock,sum(ingestion) AS ingestion,
 count(DISTINCT linked_group) AS linked_groups,sum(followup) AS followups FROM scoped GROUP BY family)
SELECT *,round(1.0*sum(heat_fire) OVER(ORDER BY heat_fire DESC,family ROWS UNBOUNDED PRECEDING) /
 sum(heat_fire) OVER(),5) AS cumulative_heat_share FROM g ORDER BY heat_fire DESC,family;
CREATE VIEW mpr_match AS
SELECT p.*,n.family,n.product,n.published,
 CASE WHEN n.notice_id IS NULL THEN 'Outside years' WHEN n.in_scope=0 THEN 'Outside scope' ELSE 'Matched' END AS match_state,
 corrected-at_factory-at_distributor-at_retail-at_consumer AS count_gap,
 round(1.0*corrected/nullif(affected,0)-total_pct,6) AS rate_gap FROM progress p LEFT JOIN notice n USING(notice_id);
CREATE VIEW review_queue AS
SELECT n.notice_id,n.published,n.year,n.product,n.family,n.in_scope,n.heat_fire,n.followup,s.literal,s.glossary,s.score,s.model,s.combined,s.threshold,
 CASE WHEN s.combined=1 AND n.in_scope=1 THEN 'Hit' WHEN s.combined=1 THEN 'Extra'
 WHEN n.in_scope=1 THEN 'Miss' ELSE 'Other' END AS outcome
FROM notice n JOIN score s USING(notice_id);
CREATE VIEW coverage AS
SELECT year,progress_status,count(*) AS notices FROM scoped GROUP BY year,progress_status ORDER BY year,progress_status;
