"""
Streamlit Page: Task List
Provides search, filtering, sorting, inline edit, deletion, bulk actions, and pagination for tasks.
"""
import streamlit as st
from datetime import date
from services.task_service import TaskService
from repository.task_repository import TaskRepository
from antigravity.retrieval import TaskRetrievalEngine
import utils.helpers as helpers
import config
import constants

# Page configuration
st.set_page_config(page_title="Task List | Antigravity To-Do", page_icon="📋", layout="wide")

# Initialize session state and inject custom CSS
config.initialize_session_state(st)
helpers.inject_custom_css()

# Instantiate Service
task_service = TaskService()
all_tasks = task_service.get_all_tasks()

# Header
st.markdown('<div class="glass-card"><h1>📋 Tasks Directory</h1><p>Search, sort, filter, update, delete, or run bulk operations on tasks.</p></div>', unsafe_allow_html=True)

# 1. Edit Mode overlay (if a task is currently selected for editing)
if st.session_state["edit_task_id"]:
    edit_task = task_service.get_task(st.session_state["edit_task_id"])
    if edit_task:
        st.markdown("### ✏️ Edit Task")
        with st.form(key="edit_task_form"):
            edit_title = st.text_input("Title", value=edit_task.title)
            edit_desc = st.text_area("Description", value=edit_task.description)
            
            col_ep, col_ec, col_ed = st.columns(3)
            with col_ep:
                # Get current index or default
                p_idx = constants.PRIORITIES.index(edit_task.priority) if edit_task.priority in constants.PRIORITIES else 1
                edit_priority = st.selectbox("Priority", constants.PRIORITIES, index=p_idx)
            with col_ec:
                c_idx = constants.CATEGORIES.index(edit_task.category) if edit_task.category in constants.CATEGORIES else 5
                edit_category = st.selectbox("Category", constants.CATEGORIES, index=c_idx)
            with col_ed:
                try:
                    current_due = date.fromisoformat(edit_task.due_date)
                except Exception:
                    current_due = date.today()
                edit_due = st.date_input("Due Date", value=current_due)
                
            col_er, col_es, _ = st.columns([1, 1, 1])
            with col_er:
                st.markdown("<br>", unsafe_allow_html=True)
                edit_reminder = st.toggle("Enable Reminder", value=edit_task.reminder)
            with col_es:
                s_idx = constants.STATUSES.index(edit_task.status) if edit_task.status in constants.STATUSES else 0
                edit_status = st.selectbox("Status", constants.STATUSES, index=s_idx)
                
            edit_tags = st.text_input("Tags (comma separated)", value=", ".join(edit_task.tags))
            
            col_eb1, col_eb2 = st.columns(2)
            with col_eb1:
                submit_edit = st.form_submit_button("💾 Save Changes", use_container_width=True)
            with col_eb2:
                cancel_edit = st.form_submit_button("❌ Cancel", use_container_width=True)
                
        if submit_edit:
            tags_list = [t.strip() for t in edit_tags.split(",") if t.strip()]
            success, msg, _ = task_service.update_task(
                task_id=edit_task.id,
                title=edit_title,
                description=edit_desc,
                priority=edit_priority,
                category=edit_category,
                due_date=edit_due.isoformat(),
                reminder=edit_reminder,
                tags=tags_list,
                status=edit_status,
                username="User"
            )
            if success:
                st.success(msg)
                st.session_state["edit_task_id"] = None
                st.rerun()
            else:
                st.error(msg)
                
        if cancel_edit:
            st.session_state["edit_task_id"] = None
            st.rerun()
    st.markdown("---")

# Main content list
if not all_tasks:
    st.info("💡 No tasks in your list yet! Go to the **Add Task** page to create one.")
else:
    # 2. Controls Panel: Filters, Search, Sort
    st.markdown("### 🔍 Filter and Sort Options")
    col_search, col_cat, col_prio, col_sort = st.columns([2, 1, 1, 1])
    
    with col_search:
        search_q = st.text_input("Search tasks (title, description, tags)", value=st.session_state["search_query"])
        st.session_state["search_query"] = search_q
    with col_cat:
        selected_category = st.selectbox("Category Filter", ["All"] + constants.CATEGORIES)
    with col_prio:
        selected_priority = st.selectbox("Priority Filter", ["All"] + constants.PRIORITIES)
    with col_sort:
        sort_by = st.selectbox("Sort By", ["Due Date", "Priority", "Title", "Created Date"])
        
    # Execute Search & Filtering via Retrieval Engine
    retrieval_engine = TaskRetrievalEngine(all_tasks)
    
    # 1. Search Query
    if search_q.strip():
        # Simulated semantic or keyword search
        scored_results = retrieval_engine.search_semantic(search_q)
        # Keep non-zero score tasks, or match with keywords if score is 0
        filtered_list = [t for t, score in scored_results if score > 0]
        if not filtered_list:
            filtered_list = retrieval_engine.search_keyword(search_q)
    else:
        filtered_list = all_tasks.copy()
        
    # 2. Field Filters
    if selected_category != "All":
        filtered_list = [t for t in filtered_list if t.category == selected_category]
    if selected_priority != "All":
        filtered_list = [t for t in filtered_list if t.priority == selected_priority]

    # 3. Sort logic
    if sort_by == "Due Date":
        filtered_list.sort(key=lambda t: t.due_date)
    elif sort_by == "Priority":
        # Sort Order: High -> Medium -> Low
        prio_order = {constants.PRIORITY_HIGH: 0, constants.PRIORITY_MEDIUM: 1, constants.PRIORITY_LOW: 2}
        filtered_list.sort(key=lambda t: prio_order.get(t.priority, 3))
    elif sort_by == "Title":
        filtered_list.sort(key=lambda t: t.title.lower())
    elif sort_by == "Created Date":
        filtered_list.sort(key=lambda t: t.created_at, reverse=True)

    # 4. Status Tabs
    tab_all, tab_pending, tab_progress, tab_completed = st.tabs([
        f"🌐 All ({len(filtered_list)})", 
        f"⏳ Pending ({sum(1 for t in filtered_list if t.status == constants.STATUS_PENDING)})", 
        f"🔄 In Progress ({sum(1 for t in filtered_list if t.status == constants.STATUS_IN_PROGRESS)})", 
        f"✅ Completed ({sum(1 for t in filtered_list if t.status == constants.STATUS_COMPLETED)})"
    ])

    def render_tasks_table(tasks_to_render: list):
        if not tasks_to_render:
            st.info("No matching tasks found.")
            return

        # Bulk selection list tracker
        selected_ids = []
        
        # Table UI
        col_select_all, col_desc_all = st.columns([1, 15])
        with col_select_all:
            st.markdown("**Select**")
        with col_desc_all:
            st.markdown("**Task details and actions**")
            
        # 5. Pagination calculation
        items_per_page = 8
        total_items = len(tasks_to_render)
        total_pages = max(1, (total_items + items_per_page - 1) // items_per_page)
        
        # Track page via session state key based on active page name/tab
        page_key = f"page_list_index"
        if page_key not in st.session_state:
            st.session_state[page_key] = 1
            
        # Ensure index isn't out of bounds if filters changes
        if st.session_state[page_key] > total_pages:
            st.session_state[page_key] = 1
            
        start_idx = (st.session_state[page_key] - 1) * items_per_page
        end_idx = min(start_idx + items_per_page, total_items)
        
        paginated_tasks = tasks_to_render[start_idx:end_idx]

        for task in paginated_tasks:
            col_check, col_details = st.columns([1, 15])
            
            with col_check:
                # Unique key for checkbox
                is_selected = st.checkbox("", key=f"chk_{task.id}")
                if is_selected:
                    selected_ids.append(task.id)
                    
            with col_details:
                # Custom border left based on priority
                priority_class = task.priority.lower()
                
                # HTML presentation card
                badge_prio = helpers.get_priority_badge(task.priority)
                badge_status = helpers.get_status_badge(task.status)
                cat_display = helpers.get_category_with_icon(task.category)
                due_display = helpers.format_date_str(task.due_date)
                
                tags_badges = "".join([helpers.get_badge_html(tag, "#34495E") for tag in task.tags])
                
                days_rem = helpers.get_days_remaining(task.due_date)
                due_alert = ""
                if task.status != constants.STATUS_COMPLETED:
                    if days_rem < 0:
                        due_alert = f'<span style="color:#E74C3C; font-weight:bold; margin-left: 10px;">⚠️ Overdue by {abs(days_rem)} days</span>'
                    elif days_rem == 0:
                        due_alert = '<span style="color:#FFA500; font-weight:bold; margin-left: 10px;">⚠️ Due today</span>'
                
                st.markdown(
                    f'<div class="task-row {priority_class}">'
                    f'<div style="flex: 1;">'
                    f'<strong style="font-size: 1.1rem;">{task.title}</strong> {due_alert}<br>'
                    f'<span style="font-size: 0.9rem; color:#BDC3C7;">{task.description}</span><br>'
                    f'<span style="font-size: 0.85rem; color:#95A5A6;">Category: <strong>{cat_display}</strong> | Due: <strong>{due_display}</strong></span><br>'
                    f'<div style="margin-top: 5px;">{badge_prio} {badge_status} {tags_badges}</div>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                
                # Action buttons inside expander or column row
                act_col1, act_col2, act_col3, act_col4 = st.columns([2, 2, 2, 8])
                with act_col1:
                    # Completed state toggle
                    if task.status == constants.STATUS_COMPLETED:
                        if st.button("Undo Complete", key=f"und_{task.id}", use_container_width=True):
                            success, msg = task_service.update_task_status(task.id, constants.STATUS_PENDING, "User")
                            if success:
                                st.toast(msg, icon="⏳")
                                st.rerun()
                    else:
                        if st.button("Complete", key=f"cmp_{task.id}", use_container_width=True):
                            success, msg = task_service.update_task_status(task.id, constants.STATUS_COMPLETED, "User")
                            if success:
                                st.toast(msg, icon="✅")
                                st.rerun()
                with act_col2:
                    if st.button("Edit", key=f"edt_{task.id}", use_container_width=True):
                        st.session_state["edit_task_id"] = task.id
                        st.rerun()
                with act_col3:
                    if st.button("Delete", key=f"del_{task.id}", use_container_width=True):
                        success, msg = task_service.delete_task(task.id, "User")
                        if success:
                            st.toast(msg, icon="🗑️")
                            st.rerun()
                        else:
                            st.error(msg)
                st.markdown("<br>", unsafe_allow_html=True)
                
        # 6. Bulk Actions and Pagination Controls
        st.markdown("---")
        bcol1, bcol2, bcol3, bcol4 = st.columns([2, 2, 4, 3])
        
        with bcol1:
            if st.button("✅ Bulk Complete", key=f"bulk_cmp_btn_{tasks_to_render[0].status}", disabled=not selected_ids, use_container_width=True):
                count, msg = task_service.bulk_complete(selected_ids, "User")
                st.success(msg)
                st.rerun()
        with bcol2:
            if st.button("🗑️ Bulk Delete", key=f"bulk_del_btn_{tasks_to_render[0].status}", disabled=not selected_ids, use_container_width=True):
                count, msg = task_service.bulk_delete(selected_ids, "User")
                st.warning(msg)
                st.rerun()
                
        with bcol4:
            # Pagination UI controls
            pcol1, pcol2, pcol3 = st.columns([1, 2, 1])
            with pcol1:
                if st.button("◀", key=f"prev_btn_{tasks_to_render[0].status}", disabled=st.session_state[page_key] <= 1):
                    st.session_state[page_key] -= 1
                    st.rerun()
            with pcol2:
                st.markdown(f"<div style='text-align: center; margin-top: 5px;'>Page {st.session_state[page_key]} of {total_pages}</div>", unsafe_allow_html=True)
            with pcol3:
                if st.button("▶", key=f"next_btn_{tasks_to_render[0].status}", disabled=st.session_state[page_key] >= total_pages):
                    st.session_state[page_key] += 1
                    st.rerun()

    # Render pages based on tab selections
    with tab_all:
        render_tasks_table(filtered_list)
        
    with tab_pending:
        pending_list = [t for t in filtered_list if t.status == constants.STATUS_PENDING]
        render_tasks_table(pending_list)
        
    with tab_progress:
        progress_list = [t for t in filtered_list if t.status == constants.STATUS_IN_PROGRESS]
        render_tasks_table(progress_list)
        
    with tab_completed:
        completed_list = [t for t in filtered_list if t.status == constants.STATUS_COMPLETED]
        render_tasks_table(completed_list)
