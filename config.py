"""
System configuration for the Antigravity To-Do List Application.
"""
import os
from dotenv import load_dotenv

# Base Directory (Workspace root)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load environment variables from .env file
load_dotenv(dotenv_path=os.path.join(BASE_DIR, ".env"))

# Retrieve API keys from loaded environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Data Directory and JSON file paths
DATA_DIR = os.path.join(BASE_DIR, "data")
TASKS_FILE = os.path.join(DATA_DIR, "tasks.json")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")

# Log Directory and File paths
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "app.log")

# Backup Directory
BACKUP_DIR = os.path.join(BASE_DIR, "backups")

# Assets Directory
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
CSS_FILE = os.path.join(ASSETS_DIR, "style.css")

def initialize_directories():
    """Ensure all required application directories exist."""
    directories = [DATA_DIR, LOG_DIR, BACKUP_DIR, ASSETS_DIR]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def initialize_session_state(st):
    """
    Initialize Streamlit session state variable defaults if not already present.
    
    :param st: The streamlit module instance.
    """
    if "theme" not in st.session_state:
        st.session_state["theme"] = "Dark"  # "Light" or "Dark"
        
    if "selected_page" not in st.session_state:
        st.session_state["selected_page"] = "Dashboard"

    if "edit_task_id" not in st.session_state:
        st.session_state["edit_task_id"] = None

    if "nlp_input" not in st.session_state:
        st.session_state["nlp_input"] = ""

    if "search_query" not in st.session_state:
        st.session_state["search_query"] = ""

    if "selected_tags" not in st.session_state:
        st.session_state["selected_tags"] = []

    if "retrieved_results" not in st.session_state:
        st.session_state["retrieved_results"] = None
        
    if "agent_memory" not in st.session_state:
        st.session_state["agent_memory"] = []
