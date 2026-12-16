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
| `test_tools.py` | Tests | runs sample phrases through the agent (writes to the real to-do list and memory) |

## Models

### Chat model: `qwen2.5:3b`

| Parameter | Value |
|---|---|
| Parameters | 3.1B |
| Context length | 32,768 tokens |
| Quantization | Q4_K_M |
| Released | September 2024 |
| License | Qwen Research License (not Apache 2.0) |
| Ollama capabilities | completion, tools |

I first tried `llama3.2:3b`, but it called a tool (`add_task`) in reply to a simple greeting, while `qwen2.5:3b` did not.

I also started with native tool calling (the `tools` parameter of Ollama), but small models are not reliable at deciding when a tool is needed. So the agent uses structured output instead: Ollama is given a JSON schema and constrains the model to answer with `thought`, `action` and `input`. This guarantees valid JSON and a known list of actions, and it worked most reliably in my tests.

Qwen2.5 was designed with improvements in following instructions, understanding structured data and generating structured output, especially JSON, which is why it works well with the JSON-schema approach used here.

It is officially multilingual (29+ languages), but at first the agent often answered in English even when the user wrote in Ukrainian. The prompt and the rules are in English and only the user message is in another language, so the small model tends to start its answer in English. This was fixed in my tests by adding a rule ("Write final_answer in the same language as the user's last message") and a second example with a Ukrainian user message and answer.

### Embedding model: `qwen3-embedding:0.6b`

| Parameter | Value |
|---|---|
| Parameters | ~0.6B (595.78M) |
| Embedding size | 1024 dimensions per embedding |
| Context length | 32K tokens |
| Quantization | Q8_0 (8-bit weights) |
| Input | Text only |

I chose it because it is small enough to run on a laptop CPU and is multilingual. It is text-only, which is all this memory needs. Larger or multimodal options such as OpenAI `text-embedding-3-large` (external API) or the multimodal variants of `embeddinggemma-2` are more than this memory needs.

## Design decisions

**Ollama and Weaviate run in Docker.** Both services are described in a single `docker-compose.yml`, so the whole infrastructure starts with one command (`docker compose up -d`) and behaves the same on any machine. Nothing needs to be installed on the host except Docker and Python. Models are stored in a Docker volume, so they are easy to remove completely (`docker compose down -v`).

Running the Ollama desktop app as a local server would also work, but the setup instructions would be longer and depend on the user's operating system, so Docker is simpler to document and reproduce.

The trade-off is that the container does not use the GPU by default, so the models run on CPU. GPU mode is available through the optional `docker-compose.gpu.yml` file.

**Memory.** Completed tasks are saved to long-term memory by code, while facts and preferences are saved when the agent decides to. Short-term memory is the last 6 chat messages.

## Handling small-model limitations (and limitations of my laptop)
- The action is always one of the known tools, because the output is constrained by a JSON schema.
- Tool errors are returned to the model as observations instead of crashing the app.
- The loop is limited to 5 steps (default).
- The history is limited to 6 messages, because the context window is small (32K).

## Known limitations
- Chat history, thought log and sidebar settings are not kept after a page reload.
- The model can still pick a wrong tool or task id.
- Paraphrased facts may be stored twice.
- Slow on CPU: the first request can take over a minute.
- If the prompt is longer than `num_ctx`, Ollama truncates it silently: in my tests it kept only the first 4 tokens and the end of the prompt, so the middle (including most of the system prompt with the rules) was lost, without any error. The agent does not detect this yet.
- Web search returns only a title and a short description of three results, not full pages. It uses the unofficial `ddgs` library, which can fail when rate-limited (the error is returned to the model as an observation).
- `test_tools.py` writes to the real to-do list and memory.

## Possible improvements
- [x] Multi-lingual chatting
- [ ] Warn when the prompt gets close to `num_ctx` (using `prompt_eval_count` from Ollama) and show it on the "Under the Hood" page
- [ ] Keep the chat history after a page reload
- [ ] Chunking for long texts before saving them to memory
- [ ] Failure tests for the agent (wrong tool, unknown task id, search errors)
- [ ] Hybrid search (BM25 + vector search) for long-term memory
- [ ] Return links in web search results and let the agent name its sources
