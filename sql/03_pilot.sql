-- Monday-based publication batches. Only useful for scheduling a second, specialist review.
-- Every notice still receives a same-day initial safety screen in the proposed process.
CREATE VIEW weekly_order AS
WITH base AS (
 SELECT q.*,s.full_text,date(q.published,'-6 days','weekday 1') week_start
 FROM review_queue q JOIN score s USING(notice_id))
SELECT *, row_number() OVER(PARTITION BY year,week_start ORDER BY published,notice_id) AS fifo_rank,
 row_number() OVER(PARTITION BY year,week_start ORDER BY full_text DESC,published,notice_id) AS rules_rank,
 row_number() OVER(PARTITION BY year,week_start ORDER BY full_text DESC,score DESC,published,notice_id) AS assisted_rank,
 row_number() OVER(PARTITION BY year,week_start ORDER BY score DESC,published,notice_id) AS model_rank
FROM base;
CREATE VIEW capacity_curve AS
WITH RECURSIVE slots(k) AS (VALUES(1) UNION ALL SELECT k+1 FROM slots WHERE k<15)
SELECT year,k,count(DISTINCT week_start) AS active_weeks,count(*) AS arrivals,sum(in_scope) AS relevant,
 sum((fifo_rank<=k)) AS used_slots,sum(in_scope*(fifo_rank<=k)) AS fifo_hits,
 sum(in_scope*(rules_rank<=k)) AS rules_hits,sum(in_scope*(model_rank<=k)) AS model_hits,
 sum(in_scope*(assisted_rank<=k)) AS assisted_hits,sum(in_scope*heat_fire*(assisted_rank>k)) AS heat_deferred,
 sum(in_scope*(assisted_rank>k)) AS relevant_deferred
FROM weekly_order CROSS JOIN slots GROUP BY year,k ORDER BY year,k;
