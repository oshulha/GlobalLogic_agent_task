from agent import run_agent

ind = 1

for text in [
    "Add a task: check the weather",
    "Remind me to buy milk",
    "Hi, how are you?",
    "What is Python?",
    "I've already bought the bottle of milk. Mark it",
    "Give me the list of tasks I need to do"
    ]:
    
    print(f"task {ind}: {text}\n---\n")
    print("final answer:", run_agent(text), "\n---\n")
    ind += 1
    # print(text, "->", response.message.tool_calls or response.message.content)