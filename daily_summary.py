#!/usr/bin/env python3
"""daily_summary.py: append a one-line summary of the tasks to a log file.

Reads the same data/tasks.json the API uses and writes a line like:
    2026-12-03 08:00: 3 tasks (1 done, 2 open)

Usage:
    python daily_summary.py
    python daily_summary.py --date 2026-12-03
"""

import argparse
import json
import os
from datetime import date

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "tasks.json")
LOG_FILE = os.path.join(BASE_DIR, "logs", "daily-summary.log")


def load_tasks() -> list:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    parser = argparse.ArgumentParser(description="Write a daily task summary to the log.")
    parser.add_argument("--date", default=date.today().isoformat(),
                        help="Date label, YYYY-MM-DD (default: today).")
    args = parser.parse_args()

    tasks = load_tasks()
    done = [t for t in tasks if t.get("done")]
    pending = [t for t in tasks if not t.get("done")]
    line = (f"{args.date}: {len(tasks)} task(s) "
            f"({len(done)} done, {len(pending)} open)")
    if pending:
        line += " | open: " + ", ".join(t["title"] for t in pending[:5])
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as handle:
        handle.write(line + "\n")
    print(line)
    print(f"Appended to {LOG_FILE}")


if __name__ == "__main__":
    main()
