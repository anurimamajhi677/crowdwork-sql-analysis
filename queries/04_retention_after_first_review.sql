-- Q4. Does a rejected first task make workers quit? (week-2 retention)
WITH reviewed AS (
  SELECT a.worker_id, a.qa_status,
         ROW_NUMBER() OVER (PARTITION BY a.worker_id ORDER BY a.submitted_at) AS n
  FROM assignments a
  WHERE a.qa_status IS NOT NULL
),
first_review AS (
  SELECT worker_id, qa_status AS first_task_result FROM reviewed WHERE n = 1
),
came_back AS (
  SELECT DISTINCT a.worker_id
  FROM assignments a JOIN workers w ON w.worker_id = a.worker_id
  WHERE julianday(a.assigned_at) - julianday(w.joined_date) >= 7
)
SELECT
  f.first_task_result,
  COUNT(*)                                                   AS workers,
  SUM(c.worker_id IS NOT NULL)                               AS active_in_week_2,
  ROUND(100.0 * SUM(c.worker_id IS NOT NULL) / COUNT(*), 1)  AS week2_retention_pct
FROM first_review f
LEFT JOIN came_back c ON c.worker_id = f.worker_id
GROUP BY f.first_task_result;
