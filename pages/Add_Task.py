"""
Streamlit Page: Add Task
Enables manual task creation with full validation and includes a natural language AI agent inputs section.
"""
import streamlit as st
from datetime import date, timedelta
from services.task_service import TaskService
from repository.task_repository import TaskRepository
from antigravity.workflow import WorkflowManager
import utils.helpers as helpers
import config
import constants

# Page configuration
st.set_page_config(page_title="Add Task | Antigravity To-Do", page_icon="➕", layout="wide")

# Initialize session state and inject custom CSS
config.initialize_session_state(st)
helpers.inject_custom_css()

# Instantiate service and workflows
task_service = TaskService()
workflow_mgr = WorkflowManager(task_service)

# Header
st.markdown('<div class="glass-card"><h1>➕ Create Task</h1><p>Add a new task manually or use the Antigravity AI Agent to parse natural language requests.</p></div>', unsafe_allow_html=True)

# Tabs for Structured Form vs AI NLP Input
tab_form, tab_agent = st.tabs(["📝 Standard Form", "🤖 Antigravity AI Assistant"])

with tab_form:
    st.markdown("### Task Details")
    
    with st.form(key="add_task_form", clear_on_submit=True):
        col_title, col_due = st.columns([2, 1])
        with col_title:
            title = st.text_input("Task Title *", placeholder="What needs to be done?", max_chars=120)
        with col_due:
            due_date = st.date_input("Due Date *", min_value=date.today())
            
        description = st.text_area("Description", placeholder="Add any details, steps or context...", height=100)
        
        col_priority, col_category, col_reminder = st.columns([1, 1, 1])
        with col_priority:
            priority = st.selectbox("Priority", constants.PRIORITIES, index=1)
        with col_category:
            category = st.selectbox("Category", constants.CATEGORIES, index=5)
        with col_reminder:
            st.markdown("<br>", unsafe_allow_html=True)
            reminder = st.toggle("Enable Reminder Alert", value=False)
            
        tags_input = st.text_input("Tags", placeholder="Enter comma-separated tags (e.g. urgent, health, online)")
        
        st.markdown("<br>", unsafe_allow_html=True)
        submit_button = st.form_submit_button(label="🚀 Save Task", use_container_width=True)
        
    if submit_button:
        # Convert values
        due_date_str = due_date.isoformat()
        tags_list = [t.strip() for t in tags_input.split(",") if t.strip()]
        
        # Execute workflow create
        success, message, created_task = task_service.create_task(
            title=title,
            description=description,
            priority=priority,
            category=category,
            due_date=due_date_str,
            reminder=reminder,
            tags=tags_list,
            username="User"
        )
        
        if success:
            st.success(f"Success: {message}")
            if created_task:
                st.balloons()
                st.markdown(
                    f"**Created Task Info:**\n"
                    f"- **ID:** `{created_task.id}`\n"
                    f"- **Title:** {created_task.title}\n"
                    f"- **Due Date:** {created_task.due_date}"
                )
        else:
            st.error(f"Error: {message}")

with tab_agent:
    st.markdown("### 🤖 Natural Language Commands")
    st.markdown(
        "Type a command and the AI Agent will parse, validate, and execute it using the Antigravity workflow.\n"
        "**Try these example commands:**\n"
        "- `add Buy grocery tomorrow priority high category shopping`\n"
        "- `create Complete project dashboard due 2026-07-28 category work`\n"
        "- `create Call mom today priority medium #personal`\n"
    )
    
    agent_input = st.text_input(
        "Enter command:",
        placeholder="add [task title] [tomorrow / next week / YYYY-MM-DD] [priority high/medium/low] [category work/shopping/...] [#tags]",
        key="nlp_command_input"
    )
    
    col_agent_btn, _ = st.columns([1, 4])
    with col_agent_btn:
        process_btn = st.button("Run Command", use_container_width=True)
        
    if process_btn and agent_input:
        with st.spinner("Processing Antigravity Workflow pipeline..."):
            pipeline_result = workflow_mgr.process_command(agent_input, username="AI_Agent")
            
            # Show Agent response
            st.subheader("Agent Intent Analysis")
            st.markdown(f'<div class="glass-card">{pipeline_result["agent_message"]}</div>', unsafe_allow_html=True)
            
            # Show Pipeline workflow response
            st.subheader("Workflow Execution Status")
            if pipeline_result["success"]:
                st.success(pipeline_result["pipeline_message"])
                st.balloons()
            else:
                st.error(pipeline_result["pipeline_message"])
                
            # Log results in memory
            st.session_state["agent_memory"].append({
                "query": agent_input,
                "success": pipeline_result["success"],
                "message": pipeline_result["pipeline_message"]
            })
            
    # Display recent agent conversation memory
    if st.session_state["agent_memory"]:
        with st.expander("Agent Memory logs", expanded=False):
            for i, log in enumerate(reversed(st.session_state["agent_memory"])):
                status_color = "🟢" if log["success"] else "🔴"
                st.markdown(f"{status_color} **Command {i+1}:** `{log['query']}` — *{log['message']}*")
