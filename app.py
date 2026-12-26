import streamlit as st

from research import demo_search, run, web_search

st.title("Multi-Agent AI Researcher")
demo = st.checkbox("Demo mode (no internet)", value=False)
question = st.text_input("Research question")
if st.button("Research") and question.strip():
    with st.spinner("Agents are working..."):
        result = run(question.strip(), demo_search if demo else web_search)
    st.markdown(result["report"])
    st.download_button("Download report", result["report"], "report.md")
