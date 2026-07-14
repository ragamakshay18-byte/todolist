"""
Streamlit Page: History
Displays a searchable, filterable audit trail database of user activities.
Includes CSV export and database clearing logic.
"""
import streamlit as st
import pandas as pd
from services.task_service import TaskService
import utils.helpers as helpers
import utils.history_manager as history_manager
import config
import constants

# Page configuration
st.set_page_config(page_title="Activity History | Antigravity To-Do", page_icon="📜", layout="wide")

# Initialize session state and inject custom CSS
config.initialize_session_state(st)
helpers.inject_custom_css()

# Header
st.markdown('<div class="glass-card"><h1>📜 Activity Audit Trail</h1><p>Trace every creation, deletion, completion, update, and database event.</p></div>', unsafe_allow_html=True)

# Load History Logs
history_list = history_manager.load_history()

if not history_list:
    st.info("No activities logged yet. Get started by adding some tasks!")
else:
    # Controls Panel
    st.markdown("### 🔍 Filters and Logs Controls")
    col_search, col_action, col_sort = st.columns([2, 1, 1])
    
    with col_search:
        search_kw = st.text_input("Search Logs", placeholder="Search task ID, title, or username...")
    with col_action:
        action_options = ["All"] + [
            constants.ACTION_CREATED, 
            constants.ACTION_UPDATED, 
            constants.ACTION_DELETED, 
            constants.ACTION_COMPLETED,
            constants.ACTION_RESTORED,
            constants.ACTION_CLEARED,
            constants.ACTION_IMPORTED,
            constants.ACTION_BACKUP,
            constants.ACTION_RESTORE
        ]
        selected_action = st.selectbox("Filter by Action", action_options)
    with col_sort:
        sort_order = st.selectbox("Sort Order", ["Newest First", "Oldest First"])

    # Filter operations
    filtered_logs = history_list.copy()
    
    if selected_action != "All":
        filtered_logs = [log for log in filtered_logs if log.get("action") == selected_action]
        
    if search_kw.strip():
        q = search_kw.lower()
        matched = []
        for log in filtered_logs:
            # Match fields
            str_rep = str(log.get("task_id", "")) + " " + str(log.get("action", "")) + " " + str(log.get("username", ""))
            if log.get("new_value"):
                str_rep += " " + str(log["new_value"])
            if log.get("old_value"):
                str_rep += " " + str(log["old_value"])
            if q in str_rep.lower():
                matched.append(log)
        filtered_logs = matched

    # Sort order logic
    if sort_order == "Newest First":
        filtered_logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    else:
        filtered_logs.sort(key=lambda x: x.get("timestamp", ""))

    # Actions col for exporting and clearing
    st.markdown("---")
    act_col1, act_col2, _ = st.columns([2, 2, 8])
    
    with act_col1:
        # CSV Export
        csv_data = history_manager.export_history_to_csv()
        if csv_data:
            st.download_button(
                label="📥 Export History CSV",
                data=csv_data,
                file_name="activity_audit_trail.csv",
                mime="text/csv",
                use_container_width=True
            )
            
    with act_col2:
        # Clear log confirmation
        if st.button("🗑️ Clear History Logs", use_container_width=True, type="secondary"):
            st.session_state["show_clear_confirm"] = True
            
    if st.session_state.get("show_clear_confirm", False):
        st.warning("⚠️ **Caution:** This will permanently delete all activities from history.json. This action cannot be undone.")
        ccol1, ccol2, _ = st.columns([1, 1, 8])
        with ccol1:
            if st.button("Yes, Clear", type="primary"):
                success = history_manager.clear_history()
                if success:
                    st.success("History cleared!")
                    st.session_state["show_clear_confirm"] = False
                    st.rerun()
        with ccol2:
            if st.button("Cancel"):
                st.session_state["show_clear_confirm"] = False
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    
    # Render logs in detailed cards
    st.subheader(f"Log Entries ({len(filtered_logs)})")
    
    # Pagination
    logs_per_page = 15
    total_logs = len(filtered_logs)
    total_pages = max(1, (total_logs + logs_per_page - 1) // logs_per_page)
    
    page_key = "page_history_index"
    if page_key not in st.session_state:
        st.session_state[page_key] = 1
        
    if st.session_state[page_key] > total_pages:
        st.session_state[page_key] = 1
        
    start_idx = (st.session_state[page_key] - 1) * logs_per_page
    end_idx = min(start_idx + logs_per_page, total_logs)
    
    paginated_logs = filtered_logs[start_idx:end_idx]

    for log in paginated_logs:
        action = log.get("action", "")
        ts = helpers.format_timestamp(log.get("timestamp", ""))
        user = log.get("username", "User")
        task_id = log.get("task_id") or ""
        old_val = log.get("old_value")
        new_val = log.get("new_value")
        
        # Color matching formatting classes
        action_class = "history-action-update"
        if action == constants.ACTION_CREATED:
            action_class = "history-action-create"
        elif action == constants.ACTION_DELETED:
            action_class = "history-action-delete"
        elif action in (constants.ACTION_COMPLETED, constants.ACTION_RESTORED):
            action_class = "history-action-complete"
            
        with st.container():
            st.markdown(
                f'<div style="background-color: rgba(255,255,255,0.01); padding: 12px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05); margin-bottom: 8px;">'
                f'<div style="display:flex; justify-content:space-between; font-size: 0.85rem; color:#95A5A6; margin-bottom: 5px;">'
                f'<span>🕒 {ts}</span>'
                f'<span>By: <strong>{user}</strong></span>'
                f'</div>'
                f'Task Action: <span class="{action_class}" style="font-size: 1rem;">{action}</span> '
                f'{"(Task ID: <code>" + task_id[:8] + "...</code>)" if task_id else ""}'
                f'</div>',
                unsafe_allow_html=True
            )
            
            # Show diff detail if available in expander
            if old_val or new_val:
                with st.expander("Details Diff View", expanded=False):
                    dcol1, dcol2 = st.columns(2)
                    with dcol1:
                        st.markdown("**Old State**")
                        if old_val:
                            st.json(old_val)
                        else:
                            st.info("None (Task created/imported)")
                    with dcol2:
                        st.markdown("**New State**")
                        if new_val:
                            st.json(new_val)
                        else:
                            st.info("None (Task deleted/purged)")
                            
    # Pagination buttons
    st.markdown("---")
    pcol1, pcol2, pcol3 = st.columns([1, 8, 1])
    with pcol1:
        if st.button("◀ Prev", key="hist_prev", disabled=st.session_state[page_key] <= 1):
            st.session_state[page_key] -= 1
            st.rerun()
    with pcol2:
        st.markdown(f"<div style='text-align: center; margin-top: 5px;'>Page {st.session_state[page_key]} of {total_pages}</div>", unsafe_allow_html=True)
    with pcol3:
        if st.button("Next ▶", key="hist_next", disabled=st.session_state[page_key] >= total_pages):
            st.session_state[page_key] += 1
            st.rerun()
