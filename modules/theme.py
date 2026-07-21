from pathlib import Path

import streamlit as st


STYLE_PATH = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "css"
    / "style.css"
)


def load_theme():
    try:
        css_content = STYLE_PATH.read_text(encoding="utf-8")
    except OSError:
        return

    st.markdown(
        f"<style>{css_content}</style>",
        unsafe_allow_html=True,
    )
