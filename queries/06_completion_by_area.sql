-- Q6. Are rural workers completing fewer tasks, and is it the area or the phone?
SELECT
  w.area,
  w.device_tier,
  COUNT(DISTINCT w.worker_id)                               AS workers,
  ROUND(100.0 * COUNT(a.submitted_at) / COUNT(*), 1)        AS completion_rate_pct
FROM assignments a
JOIN workers w ON w.worker_id = a.worker_id
GROUP BY w.area, w.device_tier
ORDER BY w.area, w.device_tier;
