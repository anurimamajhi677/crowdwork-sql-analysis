-- Q1. Where do tasks drop off? Assigned -> started -> submitted -> accepted by QA.
SELECT
  COUNT(*)                                                    AS assigned,
  COUNT(started_at)                                           AS started,
  COUNT(submitted_at)                                         AS submitted,
  SUM(qa_status = 'accepted')                                 AS accepted,
  ROUND(100.0 * COUNT(started_at)   / COUNT(*), 1)            AS start_rate_pct,
  ROUND(100.0 * COUNT(submitted_at) / COUNT(started_at), 1)   AS submit_rate_of_started_pct,
  ROUND(100.0 * SUM(qa_status = 'accepted') / COUNT(submitted_at), 1) AS qa_accept_rate_pct
FROM assignments;
