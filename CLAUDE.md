# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`dota-agent` is a LangChain + OpenAI conversational agent focused on Dota 2. It has three tools: RAG over the local patch 7.41c PDF, Tavily web search, and current datetime. The chat interface runs in Streamlit.

Managed with [uv](https://docs.astral.sh/uv/) and Python 3.12.

## Commands

```bash
# Install dependencies
uv sync

# Run the Streamlit app
uv run streamlit run main.py

# Test RAG indexing in isolation
uv run python -c "from rag import get_or_create_vector_store; vs = get_or_create_vector_store(); print(vs._collection.count(), 'chunks')"

# Add a dependency
uv add <package>
```

## Architecture

```
main.py          # entry point: calls app/chat.run()
source/
  rag.py         # ChromaDB + OllamaEmbeddings; idempotent PDF indexing
  tools.py       # tool definitions: get_current_datetime, get_tavily_tool, get_rag_tool
  agent.py       # create_agent_graph() — assembles LLM + tools via create_agent
app/
  chat.py        # Streamlit UI in run(); cache_resource, session state, astream_events
```

- `source/rag.py` — loads `data/Notas del parche 7.41c de Dota 2.pdf`, splits into chunks, embeds with `OllamaEmbeddings(llama3)`, persists to ChromaDB at `data/chroma_db/`. Skips indexing if collection already has documents.
- `source/tools.py` — three tools: `@tool get_current_datetime`, `get_tavily_tool()`, `get_rag_tool(retriever)`.
- `source/agent.py` — builds the LangChain 1.x agent via `create_agent` (returns a LangGraph `CompiledStateGraph`). LLM is `ChatOllama(model="llama3")`.
- `app/chat.py` — Streamlit UI in `run()`. Uses `@st.cache_resource` to load the agent once. Maintains `lc_history` (`HumanMessage`/`AIMessage`) and `messages` (display dicts) in session state. Streams token-by-token via `astream_events(..., version="v2")` on `on_chat_model_stream` events.

## Environment

Requires a `.env` file in the project root:
```
OPENAI_API_KEY=sk-...
TAVILY_API_KEY=tvly-...
```

`data/chroma_db/` is gitignored (generated on first run).

## Key API notes (LangChain 1.x)

- Agent input: `{"messages": [HumanMessage(...), ...]}` — a flat message list, not `{"input": ..., "chat_history": ...}`
- Tavily tool: `TavilySearch` from `langchain_tavily` (not `TavilySearchResults`)
- Retriever tool: `create_retriever_tool` from `langchain_core.tools.retriever`
- `create_agent` from `langchain.agents` replaces the old `create_openai_tools_agent` + `AgentExecutor` pattern
