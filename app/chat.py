import asyncio

import nest_asyncio
import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

nest_asyncio.apply()


def run():
    st.set_page_config(
        page_title="Dota 2 Agent — Parche 7.41c",
        page_icon="🎮",
        layout="centered",
    )

    st.title("🎮 Agente Dota 2 — Parche 7.41c")
    st.caption("Pregunta sobre cambios de héroes, objetos, mecánicas y más.")

    @st.cache_resource(show_spinner="Cargando agente y base de conocimiento...")
    def load_agent():
        from src.agent import create_agent_graph
        return create_agent_graph()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "lc_history" not in st.session_state:
        st.session_state.lc_history = []

    agent = load_agent()

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_input := st.chat_input("Escribe tu pregunta sobre Dota 2..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        history = st.session_state.lc_history[-10:]
        input_messages = history + [HumanMessage(content=user_input)]

        with st.chat_message("assistant"):
            placeholder = st.empty()
            full_response = ""

            async def stream():
                nonlocal full_response
                async for event in agent.astream_events(
                    {"messages": input_messages},
                    version="v2",
                ):
                    if event["event"] == "on_chat_model_stream":
                        chunk = event["data"]["chunk"]
                        if chunk.content:
                            full_response += chunk.content
                            placeholder.markdown(full_response + "▌")
                placeholder.markdown(full_response)

            asyncio.run(stream())

        st.session_state.messages.append({"role": "assistant", "content": full_response})
        st.session_state.lc_history.append(HumanMessage(content=user_input))
        st.session_state.lc_history.append(AIMessage(content=full_response))
