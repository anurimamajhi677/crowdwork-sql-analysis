-- Q3. Do new workers get rejected more often by QA?
SELECT
  CASE WHEN julianday(a.assigned_at) - julianday(w.joined_date) < 7
       THEN '1. first week' ELSE '2. after first week' END   AS worker_tenure,
  t.task_type,
  COUNT(*)                                                    AS reviewed_tasks,
  ROUND(100.0 * SUM(a.qa_status = 'accepted') / COUNT(*), 1)  AS qa_accept_rate_pct
FROM assignments a
JOIN workers w ON w.worker_id = a.worker_id
JOIN tasks   t ON t.task_id   = a.task_id
WHERE a.qa_status IS NOT NULL
GROUP BY worker_tenure, t.task_type
ORDER BY t.task_type, worker_tenure;
