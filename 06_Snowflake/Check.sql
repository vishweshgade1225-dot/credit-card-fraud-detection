WITH hourly(hour_id,volume,frauds,reviews,found,missed,false_alerts) AS (
 SELECT * FROM VALUES
(36,7688,8,5,5,3,0),
(37,7780,8,5,4,4,1),
(38,8541,10,5,5,5,0),
(39,8625,12,5,3,9,2),
(40,8667,8,5,5,3,0),
(41,8284,17,5,5,12,0),
(42,8432,18,5,5,13,0),
(43,7655,12,5,5,7,0),
(44,7776,10,5,4,6,1),
(45,7808,2,5,0,2,5),
(46,6464,6,5,2,4,3),
(47,4856,4,5,2,2,3)
)
SELECT SUM(volume) AS transactions, SUM(frauds) AS frauds, SUM(found) AS detected,
 SUM(missed) AS missed, SUM(false_alerts) AS false_alerts,
 ROUND(100.0*SUM(found)/SUM(reviews),2) AS precision_pct,
 ROUND(100.0*SUM(found)/SUM(frauds),2) AS recall_pct FROM hourly;
