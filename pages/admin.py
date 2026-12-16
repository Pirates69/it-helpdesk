"""Admin dashboard for the support team."""
import hmac
import os

import streamlit as st
from dotenv import load_dotenv

import tickets

load_dotenv()
st.title("🛠️ Admin Dashboard")

expected = os.getenv("ADMIN_PASSWORD", "")
if not expected:
    st.error("Set ADMIN_PASSWORD in the .env file.")
    st.stop()
entered = st.text_input("Password", type="password")
if not hmac.compare_digest(entered.encode(), expected.encode()):
    st.stop()

rows = tickets.list_tickets()
st.metric("Open tickets", sum(t["status"] == "open" for t in rows))

for t in rows:
    with st.expander(f"#{t['id']} · {t['status']}"):
        st.text(t["question"])
        with st.form(f"ticket-{t['id']}"):
            status = st.selectbox("Status", tickets.STATUSES, index=tickets.STATUSES.index(t["status"]))
            reply = st.text_area("Reply", value=t["reply"])
            if st.form_submit_button("Save"):
                tickets.update_ticket(t["id"], status, reply)
                st.rerun()
