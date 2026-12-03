"""rest-api-automation: a small task API plus a daily summary script.

Run the API with:
    uvicorn app:app --reload --port 8000

Then open http://127.0.0.1:8000/docs for the interactive docs.

The daily summary script reads the same task file and appends one line
to logs/daily-summary.log:
    python daily_summary.py
"""

import json
import os
import threading
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "tasks.json")
_lock = threading.Lock()

app = FastAPI(title="Task API", description="Small portfolio task API.")


class TaskCreate(BaseModel):
    title: str
    done: bool = False


class Task(TaskCreate):
    id: int


def _load() -> List[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, encoding="utf-8") as handle:
        return json.load(handle)


def _save(tasks: List[dict]) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as handle:
        json.dump(tasks, handle, indent=2)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/tasks", response_model=List[Task])
def list_tasks(done: Optional[bool] = None) -> List[dict]:
    tasks = _load()
    if done is not None:
        tasks = [t for t in tasks if t["done"] is done]
    return tasks


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task: TaskCreate) -> dict:
    with _lock:
        tasks = _load()
        new_id = max((t["id"] for t in tasks), default=0) + 1
        item = {"id": new_id, "title": task.title, "done": task.done}
        tasks.append(item)
        _save(tasks)
    return item


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, done: bool) -> dict:
    with _lock:
        tasks = _load()
        for item in tasks:
            if item["id"] == task_id:
                item["done"] = done
                _save(tasks)
                return item
    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int) -> None:
    with _lock:
        tasks = _load()
        remaining = [t for t in tasks if t["id"] != task_id]
        if len(remaining) == len(tasks):
            raise HTTPException(status_code=404, detail="Task not found")
        _save(remaining)
    return None
