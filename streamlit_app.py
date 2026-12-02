import streamlit as st

st.set_page_config(
    page_title="Intraday Stock Analyzer",
    page_icon="📈",
    layout="wide",
)

from app.main import run_app

run_app()
