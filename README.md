# Local AI Agent (GlobalLogic internship task)

An autonomous assistant that runs locally: Streamlit UI, Ollama LLM, Weaviate long-term memory.

## Features
- Configurable user profile and agent persona
- Reasoning loop: Thought -> Tool -> Observation -> Answer
- Tools: web search (DuckDuckGo), persistent to-do list, save to memory
- Short-term memory (last 6 chat messages) and long-term memory (RAG)
- Proactive reminder about unfinished tasks on startup and after task updates
- "Under the Hood" page: raw messages, stored memories, search distances, thought log

## Requirements
- Python 3.10+ (developed on 3.11)
- Docker with Docker Compose

## Setup

1. Start Ollama and Weaviate:

Choose one of the following options depending on your hardware.

CPU mode:
```powershell
docker compose up -d
```

GPU mode (NVIDIA):
```powershell
docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d
```

2. Wait a few seconds, then pull the models (about 2.5 GB):

```powershell
docker compose exec ollama ollama pull qwen2.5:3b
docker compose exec ollama ollama pull qwen3-embedding:0.6b
```

3. Install Python dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```powershell
streamlit run app.py
```

Internet access is needed for web search. The models run locally.

## Project structure

| File | Layer | Purpose |
|---|---|---|
| `app.py` | UI | Streamlit pages and sidebar |
| `agent.py` | Logic | prompt and reasoning loop |
| `tools.py` | Logic | tool registry and web search tool |
| `memory.py` | Data | memory tools, Weaviate long-term memory |
| `todo.py` | Data | todo tools, to-do list stored in `todo.json` |

## Handling small-model limitations (and limitations of my laptop)
- I use `qwen2.5:3b`. I first tried `llama3.2:3b`, but it called a tool (`add_task`) in reply to a simple greeting, while `qwen2.5:3b` did not. I also started with native tool calling (the `tools` parameter of Ollama), but small models are not reliable at deciding when a tool is needed. So the agent uses structured output instead: Ollama is given a JSON schema and constrains the model to answer with `thought`, `action` and `input`. This guarantees valid JSON and a known list of actions, and it worked most reliably in my tests.
- Output is constrained by a JSON schema, so the action is always one of the known tools.
- Tool errors are returned to the model as observations instead of crashing the app.
- The loop is limited to 5 steps (default).
- Long-term memory (RAG): Completed tasks are saved to memory by code; facts and preferences are saved when the agent decides to.
- Long-term memory uses a separate embedding model, `qwen3-embedding:0.6b`. It has ~0.6B (595.78M) parameters, embedding size - 1024 dimensions per embedding, context length is 32K tokens, quantization is Q8_0 (8-bit weights), input is text only. I chose it because it is more capable than the very simple `nomic-embed-text`, and still small enough to run on a laptop CPU. Larger or multimodal options such as OpenAI `text-embedding-3-large` or `embeddinggemma-2` are heavier or need an external API, which is more than this text-only memory needs.

## Known limitations
- Chat history, thought log and sidebar settings are not kept after a page reload.
- The model can still pick a wrong tool or task id.
- Paraphrased facts may be stored twice.
- Slow on CPU: the first request can take over a minute.

## Design decisions

**Ollama and Weaviate run in Docker.** Both services are described in a single `docker-compose.yml`, so the whole infrastructure starts with one command (`docker compose up -d`) and behaves the same on any machine. Nothing needs to be installed on the host except Docker and Python. Models are stored in a Docker volume, so they are easy to remove completely (`docker compose down -v`).
Also, there was a solution, where we run Ollama desktop app as a local server. That would work too, but the setup instructions would be longer and depend on the user's operating system, so Docker is simpler to document and reproduce. 
The trade-off is that the container does not use the GPU by default, so the models run on CPU. 

## Possible improvements 
Look for improvements in the `improvements` branch