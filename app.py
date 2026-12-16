"""Chat screen. Run: streamlit run app.py"""
import uuid

import streamlit as st
from dotenv import load_dotenv

import search
import tickets

load_dotenv()
st.title("💬 IT Helpdesk Chatbot")


@st.cache_resource
def get_index():
    model = search.load_model()
    chunks = search.load_faq()
    return model, chunks, search.embed(model, chunks)


st.session_state.setdefault("user", str(uuid.uuid4()))
st.session_state.setdefault("chat", [])

for role, text in st.session_state.chat:
    st.chat_message(role).markdown(text)

if question := st.chat_input("Describe your IT problem"):
    st.chat_message("user").markdown(question)
    model, chunks, vectors = get_index()
    matches = search.search(model, question, chunks, vectors)
    reply = search.answer(question, matches) if matches else None
    if reply is None:
        number = tickets.create_ticket(st.session_state.user, question)
        reply = f"I could not solve this, so I created ticket #{number} for the support team."
    st.chat_message("assistant").markdown(reply)
    st.session_state.chat += [("user", question), ("assistant", reply)]

with st.sidebar:
    st.header("My tickets")
    st.button("Refresh")
    for t in tickets.list_tickets(st.session_state.user):
        st.markdown(f"**#{t['id']}** · {t['status']}")
        st.caption(t["question"])
        if t["reply"]:
            st.info(t["reply"])
