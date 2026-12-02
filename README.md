# Crowd-Work Platform: SQL Funnel and Retention Analysis

SQL analysis of a smartphone crowd-work platform where workers record speech, annotate text and evaluate AI answers in Indian languages. It finds where tasks drop off, why new workers quit, and what workers really earn per hour, and turns each finding into a product decision and an experiment.

By Anurima Majhi.

> **About the data:** this is a **simulated** dataset (2,000 workers, 1,500 tasks, about 50,000 task assignments) made with [`data/generate_data.py`](data/generate_data.py). No real company data is used. Realistic patterns were built into the simulation on purpose, so the point of this project is the **SQL and the product thinking**, not the specific numbers.

## Findings at a glance
| Question | Key number | Product decision |
|---|---|---|
| Where do tasks drop off? | Only **61%** of assigned tasks end as accepted work | Track the full funnel, not just submissions |
| Which task leaks most? | Speech on low-end phones completes **51%** vs **~79%** for the rest | Shorter clips + offline upload (A/B test) |
| Are new workers rejected more? | First-week QA pass **65-72%** vs **82-88%** later | Better onboarding, not stricter QA |
| Does a rejected first task cause churn? | Week-2 retention **63%** vs **74%** | Practice task + clear rejection reasons (pilot) |
| What do workers earn per hour? | **INR 89-94** on low-end vs **INR 126-132** on mid-range phones | Account for the phone in pay or time estimates |
| Is it the area or the phone? | **66%** vs **79%** completion in both rural and urban areas | Target low-end phones, not "rural users" |

## Tables
| Table | What it holds |
|---|---|
| `workers` | language, rural or urban, phone tier (low-end or mid-range), joining date |
| `tasks` | task type (speech recording, text annotation, AI evaluation), language, payout in INR, estimated minutes |
| `assignments` | one row per task given to a worker: assigned, started and submitted times, and QA result |

## Questions, queries and findings
All results: [`results.md`](results.md)

### Q1. Where do tasks drop off? ([query](queries/01_task_funnel.sql))
**SQL used:** `COUNT`, conditional `SUM`, rates.
**Finding:** of about 50,000 assigned tasks, 82% are started, 88% of started tasks are submitted, and 83% of submitted tasks pass QA. Only about 61% of assigned tasks end as accepted work.

### Q2. Which tasks lose the most workers, and does the phone matter? ([query](queries/02_dropoff_by_task_and_device.sql))
**SQL used:** `JOIN` across 3 tables, `GROUP BY` two columns.
**Finding:** speech recording on low-end phones completes only **51%** of the time, compared with **78-80%** for every other task and phone combination. The drop happens both at start (71% start rate) and before submission.
**Decision:** fix speech recording for low-end phones first. It is the biggest single leak.
**Experiment:** A/B test shorter audio clips plus an offline "save and upload later" mode for low-end phones. Success metric: completion rate for low-end speech tasks.

### Q3. Do new workers get rejected more by QA? ([query](queries/03_qa_accept_by_tenure.sql))
**SQL used:** `CASE WHEN` to bucket tenure, date maths with `julianday`.
**Finding:** in their first week, workers pass QA **65-72%** of the time, against **82-88%** later, across all task types.
**Decision:** new workers need better onboarding, not stricter QA.

### Q4. Does a rejected first task make workers quit? ([query](queries/04_retention_after_first_review.sql))
**SQL used:** CTEs (`WITH`), window function `ROW_NUMBER() OVER (PARTITION BY ...)`, `LEFT JOIN`.
**Finding:** workers whose first reviewed task was rejected have **63%** week-2 retention, against **74%** for workers whose first task was accepted.
**Decision and experiment:** pilot a practice task with instant feedback before the first paid task, and show a clear reason when a task is rejected. Success metrics: first-task acceptance rate and week-2 retention.

### Q5. What do workers really earn per hour? ([query](queries/05_earnings_per_hour.sql))
**SQL used:** time differences in minutes, `SUM` and `AVG` by group.
**Finding:** low-end phone users earn about **INR 89-94 an hour** against **INR 126-132** on mid-range phones for the same tasks, because tasks take them longer.
**Decision:** for fair wages, pay or time estimates should account for the phone, or the app should be made lighter for low-end phones.

### Q6. Is it the area or the phone? ([query](queries/06_completion_by_area.sql))
**SQL used:** `COUNT(DISTINCT ...)`, `GROUP BY` two columns.
**Finding:** completion is about **66%** on low-end phones and about **79%** on mid-range phones, in **both** rural and urban areas. The phone explains the gap, not the location.
**Decision:** target fixes at low-end phones, not at "rural users" in general.

## Summary of recommendations
1. Fix speech recording on low-end phones (biggest drop-off).
2. Add a practice task and clear rejection reasons for new workers (QA and retention).
3. Make sure low-end phone users are not paid less per hour for the same work.

## Run it yourself
Needs only Python 3 (SQLite is built in).
```bash
python3 data/generate_data.py
python3 run_queries.py
```
Or open `data/crowdwork.db` in any SQLite tool and run the files in [`queries/`](queries/).

Built with Claude Code.
