import json
from pathlib import Path

FILE = Path(__file__).with_name("todo.json")


def load() -> list[dict]:
    if not FILE.exists():
        return []
    return json.loads(FILE.read_text(encoding="utf-8"))


def _save(tasks: list[dict]) -> None:
    FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")


def add_task(title: str) -> str:
    """Add a new task to the user's to-do list.
    Use only when the user asks to add or remember a task.

    Args:
        title: Short task description, e.g. "check the weather"
    """
    tasks = load()
    task_id = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": task_id, "title": title.strip(), "done": False})
    _save(tasks)

    return f"Added task #{task_id}: {title} with status ToDo"


def list_tasks(_: str = "") -> str:
    """Get all tasks from the to-do list with their ids and statuses."""
    lines = [
        f"{{\ntask_id: {t['id']},\nstatus: {'done' if t['done'] else 'open'},\ntitle: {t['title']}\n}}"
        for t in load()
    ]
    return "\n".join(lines) or "The to-do list is empty."


def complete_task(task_id: int) -> str:
    """Mark a task as done.
    If you do not know the id, call list_tasks first.

    Args:
        task_id: Numeric id of the task
    """
    try:
        task_id = int(task_id)          # "1" -> 1
    except ValueError:
        return f"task_id must be a number, got '{task_id}'. Current tasks:\n{list_tasks()}"
    tasks = load()
    for t in tasks:
        if t["id"] == int(task_id):
            t["done"] = True
            _save(tasks)
            return f"Done: {t['title']}"
    return f"No task with id {task_id}. Current tasks:\n{list_tasks()}"
