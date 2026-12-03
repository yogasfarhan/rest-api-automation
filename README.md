# rest-api-automation

A small task REST API (FastAPI) plus a daily summary automation script that
reads the same task file and appends a one-line summary to a log. This is a
portfolio sample project that shows a CRUD API, JSON file persistence, and
a tiny scheduled-job style script. It is not a product and it has no users,
clients, or usage numbers.

## Install

```bash
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs for the interactive API docs.

```bash
# Health check
curl http://127.0.0.1:8000/health
# {"status":"ok"}

# Create a task
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write video script"}'
# {"id":1,"title":"Write video script","done":false}

# List tasks, optionally filtered
curl http://127.0.0.1:8000/tasks
curl "http://127.0.0.1:8000/tasks?done=false"

# Mark done, then delete
curl -X PATCH "http://127.0.0.1:8000/tasks/1?done=true"
curl -X DELETE http://127.0.0.1:8000/tasks/1
```

Tasks are stored in `data/tasks.json` (created on first write).

## Run the daily summary

```bash
python daily_summary.py
# 2026-12-03: 3 task(s) (1 done, 2 open) | open: Write video script, Edit captions
# Appended to logs/daily-summary.log

python daily_summary.py --date 2026-12-03
```

Run it once a day (cron, scheduled task, or manually) to keep a simple
history of open work.

## Project layout

- `app.py` — the FastAPI app (health, list, create, update, delete)
- `daily_summary.py` — the automation script (reads tasks, appends a log line)
- `requirements.txt` — `fastapi` and `uvicorn`
- `data/` and `logs/` are created at runtime and are git-ignored
