-- Q2. Which task types lose the most workers, and does the phone matter?
SELECT
  t.task_type,
  w.device_tier,
  COUNT(*)                                                  AS assigned,
  ROUND(100.0 * COUNT(a.started_at)   / COUNT(*), 1)        AS start_rate_pct,
  ROUND(100.0 * COUNT(a.submitted_at) / COUNT(*), 1)        AS completion_rate_pct
FROM assignments a
JOIN workers w ON w.worker_id = a.worker_id
JOIN tasks   t ON t.task_id   = a.task_id
GROUP BY t.task_type, w.device_tier
ORDER BY completion_rate_pct;
