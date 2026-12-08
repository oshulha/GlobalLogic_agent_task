from todo import add_task, list_tasks, complete_task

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

TOOLS = {
    "web_search": web_search,
    "add_task": add_task,
    "list_tasks": list_tasks,
    "complete_task": complete_task,
}