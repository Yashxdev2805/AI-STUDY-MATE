import streamlit as st

def render_brief(brief):
    st.markdown(brief)
    st.download_button(
        "Download study brief",
        data=brief,
        file_name="studymate_study_brief.md",
        mime="text/markdown",
        use_container_width=False
    )
