"""
Streamlit Page: Dashboard
Provides a premium visual analytics summary of tasks.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from services.task_service import TaskService
from repository.task_repository import TaskRepository
import utils.helpers as helpers
import utils.history_manager as history_manager
import config
import constants

# Page configuration
st.set_page_config(page_title="Dashboard | Antigravity To-Do", page_icon="📊", layout="wide")

# Initialize session state and inject custom CSS
config.initialize_session_state(st)
helpers.inject_custom_css()

# Instantiate Service
task_service = TaskService()
tasks = task_service.get_all_tasks()

# Header
st.markdown('<div class="glass-card"><h1>📊 Dashboard Analytics</h1><p>Real-time insights and task performance analytics.</p></div>', unsafe_allow_html=True)

if not tasks:
    st.info("💡 You have no tasks yet! Go to **Add Task** page to create your first task.")
else:
    # 1. Metric Calculations
    total_tasks = len(tasks)
    pending_tasks = sum(1 for t in tasks if t.status == constants.STATUS_PENDING)
    in_progress_tasks = sum(1 for t in tasks if t.status == constants.STATUS_IN_PROGRESS)
    completed_tasks = sum(1 for t in tasks if t.status == constants.STATUS_COMPLETED)
    
    # Tasks due today
    today_str = date.today().isoformat()
    today_tasks = sum(1 for t in tasks if t.due_date == today_str)
    
    completion_rate = helpers.calculate_completion_percentage([t.to_dict() for t in tasks])
    
    # 2. Metric Grid UI
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric(label="Total Tasks", value=total_tasks)
    with col2:
        st.metric(label="Pending / In Progress", value=f"{pending_tasks} / {in_progress_tasks}")
    with col3:
        st.metric(label="Completed Tasks", value=completed_tasks)
    with col4:
        st.metric(label="Due Today", value=today_str if today_tasks == 0 else f"{today_tasks} ⚠️" if today_tasks > 0 else "0")
    with col5:
        st.metric(label="Completion Rate", value=f"{completion_rate}%")
        
    st.markdown("### Progress toward completion")
    st.progress(completion_rate / 100.0)
    st.write("")

    # 3. Charts Area
    st.markdown("### 📈 Visual Breakdown")
    chart_col1, chart_col2 = st.columns(2)
    
    df = pd.DataFrame([t.to_dict() for t in tasks])
    
    with chart_col1:
        st.markdown("#### Tasks by Category")
        category_counts = df["category"].value_counts().reset_index()
        category_counts.columns = ["Category", "Count"]
        
        # Color matching constants colors where possible
        colors = [constants.COLOR_MAP.get(cat, "#7F8C8D") for cat in category_counts["Category"]]
        fig_pie = px.pie(
            category_counts, 
            values="Count", 
            names="Category",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#FFFFFF"),
            legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with chart_col2:
        st.markdown("#### Tasks by Priority")
        priority_counts = df["priority"].value_counts().reindex(constants.PRIORITIES, fill_value=0).reset_index()
        priority_counts.columns = ["Priority", "Count"]
        
        fig_bar = px.bar(
            priority_counts, 
            x="Priority", 
            y="Count",
            color="Priority",
            color_discrete_map={
                constants.PRIORITY_LOW: constants.COLOR_MAP[constants.PRIORITY_LOW],
                constants.PRIORITY_MEDIUM: constants.COLOR_MAP[constants.PRIORITY_MEDIUM],
                constants.PRIORITY_HIGH: constants.COLOR_MAP[constants.PRIORITY_HIGH]
            }
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#FFFFFF"),
            xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            showlegend=False
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# 4. Recent Activity Feed
st.markdown("---")
st.markdown("### 🔔 Recent Activity Feed")

history_logs = history_manager.load_history()
if not history_logs:
    st.text("No history actions logged yet.")
else:
    # Get last 8 logs, newest first
    recent_logs = sorted(history_logs, key=lambda x: x.get("timestamp", ""), reverse=True)[:8]
    
    for log in recent_logs:
        action = log.get("action", "")
        ts = helpers.format_timestamp(log.get("timestamp", ""))
        user = log.get("username", "User")
        
        # HTML formatting based on action type
        action_class = "history-action-update"
        if action == constants.ACTION_CREATED:
            action_class = "history-action-create"
        elif action == constants.ACTION_DELETED:
            action_class = "history-action-delete"
        elif action in (constants.ACTION_COMPLETED, constants.ACTION_RESTORED):
            action_class = "history-action-complete"
            
        task_id = log.get("task_id") or ""
        task_details = ""
        
        if log.get("new_value"):
            task_details = f" - Title: **{log['new_value'].get('title')}**"
        elif log.get("old_value"):
            task_details = f" - Title: **{log['old_value'].get('title')}**"
            
        task_ref = f' on task <code style="font-size: 0.8rem;">{task_id[:8]}...</code>' if task_id else ""
            
        st.markdown(
            f'<div class="history-item">'
            f'<span style="font-size: 0.85rem; color:#7F8C8D;">[{ts}]</span> '
            f'<strong>{user}</strong> performed '
            f'<span class="{action_class}">{action}</span>{task_ref}{task_details}'
            f'</div>',
            unsafe_allow_html=True
        )
