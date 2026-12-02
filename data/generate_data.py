"""Generate a SIMULATED dataset for a smartphone crowd-work platform.

Workers record speech, annotate text and evaluate AI answers on their phones.
No real company data is used. Patterns are built in on purpose so the SQL
queries have something realistic to find. Fixed random seed, so the same
database is produced every time.

Usage: python3 data/generate_data.py   ->   data/crowdwork.db
"""
import os, random, sqlite3
from datetime import datetime, timedelta

random.seed(42)
HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "crowdwork.db")

LANGUAGES = ["Hindi", "Odia", "Marathi", "Kannada", "Telugu"]
TASK_TYPES = {  # type: (payout INR, estimated minutes)
    "speech_recording": (12, 6),
    "text_annotation": (8, 4),
    "ai_evaluation": (20, 10),
}

if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.executescript("""
CREATE TABLE workers (
  worker_id    INTEGER PRIMARY KEY,
  language     TEXT,
  area         TEXT,     -- rural / urban
  device_tier  TEXT,     -- low_end / mid_range
  joined_date  TEXT      -- YYYY-MM-DD
);
CREATE TABLE tasks (
  task_id      INTEGER PRIMARY KEY,
  task_type    TEXT,
  language     TEXT,
  payout_inr   INTEGER,
  est_minutes  INTEGER
);
CREATE TABLE assignments (
  assignment_id INTEGER PRIMARY KEY,
  worker_id     INTEGER REFERENCES workers(worker_id),
  task_id       INTEGER REFERENCES tasks(task_id),
  assigned_at   TEXT,
  started_at    TEXT,    -- NULL if never started
  submitted_at  TEXT,    -- NULL if never submitted
  qa_status     TEXT     -- accepted / rejected / NULL if not submitted
);
""")

# tasks: 300 per language
tasks, tid = [], 0
for lang in LANGUAGES:
    for _ in range(300):
        tid += 1
        ttype = random.choices(list(TASK_TYPES), weights=[0.45, 0.35, 0.20])[0]
        pay, mins = TASK_TYPES[ttype]
        tasks.append((tid, ttype, lang, pay, mins))
con.executemany("INSERT INTO tasks VALUES (?,?,?,?,?)", tasks)
tasks_by_lang = {l: [t for t in tasks if t[2] == l] for l in LANGUAGES}

start = datetime(2026, 9, 1)
workers, assignments, aid = [], [], 0
for wid in range(1, 2001):
    lang = random.choice(LANGUAGES)
    area = random.choices(["rural", "urban"], weights=[0.7, 0.3])[0]
    device = random.choices(["low_end", "mid_range"], weights=[0.6 if area == "rural" else 0.3, 0.4 if area == "rural" else 0.7])[0]
    joined = start + timedelta(days=random.randint(0, 55))
    workers.append((wid, lang, area, device, joined.strftime("%Y-%m-%d")))

    first_rejected = None
    for week in range(8):
        # churn: decided at the start of each week after week 1
        if week == 1:
            stop = 0.50 if first_rejected else 0.22
            if random.random() < stop:
                break
        elif week > 1 and random.random() < 0.12:
            break
        for _ in range(random.randint(3, 8)):
            aid += 1
            t = random.choice(tasks_by_lang[lang])
            ttype = t[1]
            assigned = joined + timedelta(days=week * 7 + random.randint(0, 6), hours=random.randint(7, 21))
            hard_upload = device == "low_end" and ttype == "speech_recording"
            p_start = 0.70 if hard_upload else 0.86
            p_submit = 0.72 if hard_upload else 0.92
            p_accept = 0.88
            if week == 0:
                p_accept -= 0.16          # new workers make more mistakes
            if ttype == "ai_evaluation":
                p_accept -= 0.06          # harder task
            started = submitted = qa = None
            if random.random() < p_start:
                s = assigned + timedelta(minutes=random.randint(5, 600))
                started = s.strftime("%Y-%m-%d %H:%M")
                if random.random() < p_submit:
                    sub = s + timedelta(minutes=max(1, int(random.gauss(t[4] * (1.4 if device == "low_end" else 1.0), 2))))
                    submitted = sub.strftime("%Y-%m-%d %H:%M")
                    qa = "accepted" if random.random() < p_accept else "rejected"
            if first_rejected is None and qa is not None:
                first_rejected = qa == "rejected"
            assignments.append((aid, wid, t[0], assigned.strftime("%Y-%m-%d %H:%M"), started, submitted, qa))

con.executemany("INSERT INTO workers VALUES (?,?,?,?,?)", workers)
con.executemany("INSERT INTO assignments VALUES (?,?,?,?,?,?,?)", assignments)
con.commit()
print(f"workers={len(workers)} tasks={len(tasks)} assignments={len(assignments)} -> {DB}")
