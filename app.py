"""
Main entry point for the Antigravity To-Do List Application.
Initializes data directories, session state, and redirects to the Dashboard.
"""
import streamlit as st
import os
import config
from logger import logger

# Initialize system directories and files
config.initialize_directories()

# Ensure data files exist with valid JSON empty list
for file_path in (config.TASKS_FILE, config.HISTORY_FILE):
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("[]")
            logger.info(f"Initialized empty storage file: {file_path}")
        except Exception as e:
            logger.critical(f"Failed to initialize file {file_path}: {e}")

# Page config
st.set_page_config(
    page_title="Antigravity To-Do App",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State Variables
config.initialize_session_state(st)

# Log session initialization
logger.info("Application session started, routing to Dashboard.")

# Redirect to Dashboard page
try:
    st.switch_page("pages/Dashboard.py")
except Exception as e:
    st.error(f"Routing failed. Make sure you run streamlit from the root directory. Error: {e}")
    st.markdown("### Please select **Dashboard** from the sidebar to begin.")
