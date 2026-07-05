from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from src.prompt import SYSTEM_PROMPT
from src.rag import get_or_create_vector_store
from src.tools import get_current_datetime, get_rag_tool, get_tavily_tool


def create_agent_graph():
    load_dotenv()

    vector_store = get_or_create_vector_store()
    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 5})

    tools = [
        get_rag_tool(retriever),
        get_tavily_tool(),
        get_current_datetime,
    ]

    llm = ChatOllama(model="llama3.1", temperature=0)
    return create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT)
