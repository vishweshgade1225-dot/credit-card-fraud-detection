-- Hourly counts for backtesting. Rank first, then join labels for evaluation.
WITH ranked AS (
 SELECT hour_id, row_id, score,
 row_number() OVER (PARTITION BY hour_id ORDER BY score DESC,row_id) AS priority
 FROM scores
)
SELECT r.hour_id, count(*) AS volume,sum(s.label) AS frauds,
 sum(case when r.priority<=5 then 1 else 0 end) AS reviews,
 sum(case when r.priority<=5 then s.label else 0 end) AS found,
 sum(case when r.priority>5 then s.label else 0 end) AS missed,
 sum(case when r.priority<=5 then 1-s.label else 0 end) AS false_alerts
FROM ranked r JOIN scores s ON r.row_id=s.row_id
GROUP BY r.hour_id ORDER BY r.hour_id
