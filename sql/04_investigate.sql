-- Run against data/quality.sqlite. These queries never modify the release.
SELECT *,round(100.0*heat_fire/scoped,1) AS heat_pct FROM annual;
SELECT * FROM pareto;
SELECT count(*) notices, count(distinct linked_group) AS groups_after_four_links, sum(heat_fire*shock) AS overlap_flags FROM scoped;
SELECT action,count(distinct notice_id) AS notices FROM scoped JOIN remedy USING(notice_id) GROUP BY action ORDER BY notices DESC;
SELECT notice_id,product,hazard FROM scoped WHERE lower(product) LIKE '%air fryer%' ORDER BY published;
SELECT notice_id,published,product,link_type,linked_group FROM scoped WHERE followup=1;
SELECT notice_id,affected,corrected,consumer_pct,total_pct,rate_gap FROM mpr_match WHERE match_state='Matched' ORDER BY notice_id;
SELECT * FROM capacity_curve WHERE year=2025 AND k IN (4,5,6,7,12);
SELECT notice_id,week_start,product,assisted_rank,heat_fire FROM weekly_order WHERE year=2025 AND in_scope=1 AND assisted_rank>6 ORDER BY week_start,assisted_rank;
SELECT notice_id,product,in_scope,full_text,round(score,3) score,assisted_rank FROM weekly_order WHERE week_start='2025-07-21' ORDER BY assisted_rank;
