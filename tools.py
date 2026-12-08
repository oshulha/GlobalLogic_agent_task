from todo import add_task, list_tasks, complete_task
from memory import save_memory
from ddgs import DDGS

def web_search(query: str) -> str:
    """Search the internet for current or unknown information.

    Args:
        query: Search query
    """
    try:
        results = DDGS().text(query, max_results=3)
    except Exception as error:
        return f"Search failed: {error}"
    return "\n".join(f"- {r['title']}: {r['body'][:300]}" for r in results) or "Nothing found."

def complete_and_remember(task_id: int) -> str:
    result = complete_task(task_id)
    if result.startswith("Done: "):
        save_memory(f"Completed task: {result.removeprefix('Done: ')}")
    return result

TOOLS = {
    "web_search": web_search,
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_and_remember,
    "save_memory": save_memory,
}