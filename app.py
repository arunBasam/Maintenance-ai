"""Web page for Task 1 (complaint triage) and Task 4 (maintenance assistant)."""
import os

import streamlit as st

# On Streamlit Cloud the key comes from "Secrets"; locally it comes from .env.
try:
    for key in ("COHERE_API_KEY", "COHERE_MODEL"):
        if key in st.secrets:
            os.environ[key] = st.secrets[key]
except FileNotFoundError:
    pass

from task1.agent import list_complaints, process
from task4.rag import answer, build_index


@st.cache_resource(show_spinner="Indexing documents (first run only)...")
def get_index():
    return build_index()


st.set_page_config(page_title="Maintenance AI")
st.title("Maintenance AI")
triage_tab, ask_tab = st.tabs(["Report a complaint", "Ask the assistant"])

with triage_tab:
    complaint = st.text_area("Describe the problem", max_chars=500,
                             placeholder="Motor on conveyor 3 is sparking")
    if st.button("Submit complaint"):
        if not complaint.strip():
            st.warning("Please type a complaint first.")
        else:
            try:
                st.json(process(complaint))
            except Exception as error:
                print(f"Triage failed: {error!r}")
                st.error("Could not process the complaint. Please try again in a minute.")

    st.subheader("Stored complaints")
    priority = st.selectbox("Priority", ["All", "High", "Medium", "Low"])
    rows = list_complaints(None if priority == "All" else priority)
    if rows:
        st.dataframe(rows, hide_index=True)
    else:
        st.caption("No complaints yet.")
    st.caption("Demo only: entries are visible to every visitor and may be cleared on restart.")

with ask_tab:
    question = st.text_input("Question", max_chars=300,
                             placeholder="Why is my pump making a rattling noise?")
    if st.button("Ask") and question.strip():
        try:
            result = answer(get_index(), question.strip())
            st.markdown(result["answer"])
            st.subheader("Retrieved chunks")
            for chunk in result["retrieved"]:
                status = "used" if chunk["id"] in result["used"] else "skipped"
                with st.expander(f"{chunk['id']} | distance {chunk['distance']} | {status}"):
                    st.text(chunk["text"])
        except Exception as error:
            print(f"Question failed: {error!r}")
            st.error("Could not answer right now. Please try again in a minute.")
