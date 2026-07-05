from datetime import datetime

from langchain_core.tools import BaseTool, tool
from langchain_core.tools.retriever import create_retriever_tool
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_tavily import TavilySearch


@tool
def get_current_datetime() -> str:
    """Retorna la fecha y hora actual. Úsala cuando el usuario pregunte qué día es hoy o la hora actual."""
    return datetime.now().strftime("%A, %d de %B de %Y — %H:%M:%S")


def get_tavily_tool() -> BaseTool:
    return TavilySearch(
        max_results=5,
        name="buscar_en_web",
        description=(
            "Busca información actualizada en internet. Úsala para noticias recientes, "
            "torneos, actualizaciones post-parche o cualquier dato que no esté en las "
            "notas del parche 7.41c."
        ),
    )


def get_rag_tool(retriever: VectorStoreRetriever) -> BaseTool:
    return create_retriever_tool(
        retriever=retriever,
        name="buscar_notas_de_parche",
        description=(
            "Busca información en las notas oficiales del parche 7.41c de Dota 2. "
            "Úsala para responder preguntas sobre cambios a héroes, objetos, "
            "mecánicas de juego o cualquier detalle específico del parche. "
            "El input debe ser una pregunta o término de búsqueda en español."
        ),
    )
