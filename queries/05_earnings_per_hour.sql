-- Q5. What do workers really earn per hour, by task type and phone?
SELECT
  t.task_type,
  w.device_tier,
  COUNT(*)                                                                  AS accepted_tasks,
  ROUND(AVG((julianday(a.submitted_at) - julianday(a.started_at)) * 1440), 1) AS avg_minutes,
  ROUND(SUM(t.payout_inr) / (SUM((julianday(a.submitted_at) - julianday(a.started_at)) * 1440) / 60.0), 0) AS inr_per_hour
FROM assignments a
JOIN workers w ON w.worker_id = a.worker_id
JOIN tasks   t ON t.task_id   = a.task_id
WHERE a.qa_status = 'accepted'
GROUP BY t.task_type, w.device_tier
ORDER BY inr_per_hour;
