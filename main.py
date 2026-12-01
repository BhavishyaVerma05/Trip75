# main.py — Application Entrypoint
import streamlit as st

try:
    st.set_page_config(
        page_title="Trip75 · College Travel Sync",
        page_icon="🎒",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
except Exception:
    pass

from app import run

if __name__ == "__main__":
    run()
