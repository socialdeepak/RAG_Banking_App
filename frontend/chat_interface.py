import streamlit as st


def render_chat(rag_chain):
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Ask about loans, accounts, or policy documents")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Searching documents..."):
                response = rag_chain.ask(question)
            st.markdown(response["answer"])
        st.session_state.messages.append({"role": "assistant", "content": response["answer"]})