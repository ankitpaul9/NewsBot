import streamlit as st

import config
import graph

CATEGORIES = ["technology", "finance", "sports"]

st.set_page_config(page_title="NewsGenie", page_icon="📰", layout="centered")
st.title("📰 NewsGenie")
st.caption("AI-powered information and news assistant")

with st.sidebar:
    st.header("Settings")
    category = st.selectbox("News category", CATEGORIES, index=0)
    st.divider()
    st.subheader("API status")
    st.write("OpenAI:", "✅ connected" if config.has_openai() else "⚠️ missing key")
    st.write("NewsAPI:", "✅ connected" if config.has_newsapi() else "⚠️ demo data")
    if not config.has_openai():
        st.warning("No OPENAI_API_KEY — general chat & web synthesis are limited. News still works.")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Ask for news or anything else…")
if prompt:
    # Prior turns become conversation history; the current prompt is the query.
    history = list(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                state = graph.run_turn(prompt, category=category, history=history)
                answer = state.get("answer") or "Sorry, I couldn't produce a response."
            except Exception as exc:  # noqa: BLE001 — never crash the UI
                answer = f"Something went wrong: {exc}"
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
