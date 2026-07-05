# 🎮 Dota 2 Agent — Parche 7.41c

Agente conversacional especializado en Dota 2, construido con **LangChain** y ejecutado enteramente con modelos locales vía **Ollama** (`llama3.1`). Responde preguntas sobre héroes, objetos y mecánicas citando las notas oficiales del parche 7.41c, y recurre a búsqueda web para todo lo que quedó fuera de ese parche (meta actual, torneos, noticias).

La interfaz es un chat en **Streamlit** con respuesta en streaming, token a token.

## Cómo funciona

El agente decide entre tres herramientas según la pregunta:

| Herramienta | Cuándo se usa |
|---|---|
| `buscar_notas_de_parche` | RAG sobre el PDF del parche 7.41c, indexado en ChromaDB con embeddings de `llama3.1` |
| `buscar_en_web` | Búsqueda actualizada vía Tavily — meta, torneos, cambios posteriores al parche |
| `get_current_datetime` | Fecha y hora actual |

El grafo del agente se arma con `create_agent` de LangChain 1.x (`src/agent.py`), que compone el LLM, el prompt de sistema (`src/prompt.py`) y las tres herramientas en un `CompiledStateGraph` de LangGraph.

## Instalación

Requiere [uv](https://docs.astral.sh/uv/), Python 3.12 y [Ollama](https://ollama.com/) corriendo localmente con el modelo `llama3.1` descargado (`ollama pull llama3.1`).

```bash
uv sync
```

Crea un archivo `.env` en la raíz del proyecto:

```
TAVILY_API_KEY=tvly-...
```

## Uso

```bash
# Levantar la app de chat
uv run streamlit run main.py

# Probar la indexación RAG de forma aislada
uv run python -c "from src.rag import get_or_create_vector_store; vs = get_or_create_vector_store(); print(vs._collection.count(), 'chunks')"
```

La primera vez que corre, indexa el PDF de las notas del parche (`data/Notas del parche 7.41c de Dota 2.pdf`) en ChromaDB; las siguientes veces reutiliza el índice persistido en `data/chroma_db/`.

## Estructura

```
main.py          # entry point: llama a app/chat.run()
src/
  rag.py         # ChromaDB + OllamaEmbeddings, indexación idempotente del PDF
  tools.py       # herramientas: datetime, búsqueda web (Tavily), RAG
  prompt.py      # system prompt del agente (rol, contexto, restricciones)
  agent.py       # create_agent_graph() — arma LLM + herramientas
app/
  chat.py        # UI de Streamlit: historial, streaming, session state
data/
  *.pdf          # notas del parche (fuente del RAG)
  chroma_db/     # índice vectorial persistido (generado, gitignored)
```

## Stack

LangChain 1.x · LangGraph · ChromaDB · Ollama (`llama3.1`) · Tavily · Streamlit
