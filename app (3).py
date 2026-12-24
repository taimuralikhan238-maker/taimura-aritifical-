import os
from datetime import date

# Turn off CrewAI's usage tracking. This must come before importing crewai.
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"

import streamlit as st

from agent import run_research

st.set_page_config(page_title="AI Research Agent", page_icon="🔎")
st.title("🔎 AI Research Agent")
st.write("Type a topic. The agent searches the web and writes a report.")


def get_api_key():
    """Read the Groq key from Streamlit secrets."""
    try:
        return st.secrets["GROQ_API_KEY"]
    except (KeyError, FileNotFoundError):
        return None


api_key = get_api_key()
if not api_key:
    st.error("GROQ_API_KEY is missing. Add it in your app's Settings > Secrets.")
    st.stop()

topic = st.text_input("Research topic", placeholder="Example: Solar energy in Pakistan")

if st.button("Write report", type="primary"):
    if not topic.strip():
        st.warning("Please type a topic first.")
    else:
        with st.spinner("Researching... this can take a minute or two."):
            try:
                report = run_research(topic.strip(), api_key)
                # Save it so it stays on screen after clicking Download
                st.session_state["report"] = report
            except Exception as error:
                st.session_state.pop("report", None)
                st.error(f"Something went wrong: {error}")
                st.info("If you see a rate limit error, wait one minute and try again.")

if "report" in st.session_state:
    st.markdown(st.session_state["report"])
    st.download_button(
        label="Download report",
        data=st.session_state["report"],
        file_name=f"research_report_{date.today()}.md",
        mime="text/markdown",
    )
