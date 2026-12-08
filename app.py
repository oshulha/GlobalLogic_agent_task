import streamlit as st

from agent import run_agent
from todo import load

from memory import all_memories, recall

st.set_page_config(page_title="Local Agent", layout="wide")

st.session_state.setdefault("history", [])
st.session_state.setdefault("last_messages", [])
st.session_state.setdefault("monologue", [])


def nudge() -> None:
    """Proactive message about the first unfinished task."""
    open_tasks = [t for t in load() if not t["done"]]
    if open_tasks:
        text = f"We still have an open task: \"{open_tasks[0]['title']}\". Shall I do it now?"
        st.session_state.history.append({"role": "assistant", "content": text})


def build_persona() -> str:
    with st.sidebar:
        st.header("User profile")
        user_name = st.text_input("Your name")
        user_info = st.text_area("About you")
        st.header("Agent persona")
        agent_name = st.text_input("Agent name", "Rex")
        role = st.text_input("Role", "Grumpy Coder")
        instructions = st.text_area("System instructions", "Answer briefly.")
    return (f"You are {agent_name}, a {role}. {instructions}\n"
            f"User name: {user_name}. About the user: {user_info}")


def agent_page() -> None:
    chat, board = st.columns([2, 1])
    prompt = st.chat_input("Message the agent")

    with chat:
        for message in st.session_state.history:
            st.chat_message(message["role"]).write(message["content"])

        if prompt:
            st.chat_message("user").write(prompt)
            try:
                with st.spinner("Thinking..."):
                    result = run_agent(prompt, persona, st.session_state.history)
            except Exception as error:
                st.error(f"Agent failed: {error}")
            else:
                st.session_state.history += [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": result["answer"]},
                ]
                st.session_state.last_messages = result["messages"]
                st.session_state.monologue.append({"query": prompt, "steps": result["trace"]})
                if any(s["action"] in ("add_task", "complete_task") for s in result["trace"]):
                    nudge()
                st.rerun()

    with board:
        st.subheader("To-Do")
        tasks = load()
        if not tasks:
            st.caption("No tasks yet.")
        for task in tasks:
            title = f"~~{task['title']}~~" if task["done"] else task["title"]
            st.markdown(f"{'✅' if task['done'] else '⬜'} **#{task['id']}** {title}")


def debug_page() -> None:
    st.subheader("Working memory (last request to Ollama)")
    st.json(st.session_state.last_messages)

    st.subheader("Long-term memory")
    st.dataframe(all_memories())
    query = st.text_input("Test a search query")
    if query:
        st.dataframe(recall(query, limit=10, max_distance=2))

    st.subheader("Internal monologue")
    for entry in reversed(st.session_state.monologue):
        with st.expander(entry["query"]):
            st.json(entry["steps"])


persona = build_persona()
page = st.navigation([
    st.Page(agent_page, title="Agent", default=True),
    st.Page(debug_page, title="Under the Hood"),
])

if "greeted" not in st.session_state:
    st.session_state.greeted = True
    nudge()          # перевірка стану на старті

page.run()