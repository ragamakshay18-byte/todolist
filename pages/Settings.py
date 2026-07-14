"""
Streamlit Page: Settings
Provides backup, recovery, database exports, imports, system-wide resets, and theme selections.
"""
import streamlit as st
import json
import os
from services.task_service import TaskService
import utils.helpers as helpers
import utils.storage as storage
import utils.history_manager as history_manager
import config
import constants

# Page configuration
st.set_page_config(page_title="Settings | Antigravity To-Do", page_icon="⚙️", layout="wide")

# Initialize session state and inject custom CSS
config.initialize_session_state(st)
helpers.inject_custom_css()

# Instantiate Service
task_service = TaskService()

# Header
st.markdown('<div class="glass-card"><h1>⚙️ Settings & System Control</h1><p>Configure layouts, manage backups, export/import database states, or perform resets.</p></div>', unsafe_allow_html=True)

# 1. Theme Configuration Panel
st.subheader("🎨 Customization & Theme")
current_theme = st.selectbox("Select Theme Accent", ["Dark Mode", "Light Mode"], index=0 if st.session_state["theme"] == "Dark" else 1)
if current_theme == "Dark Mode" and st.session_state["theme"] != "Dark":
    st.session_state["theme"] = "Dark"
    st.success("Theme changed to Dark Mode. Some elements may re-render.")
elif current_theme == "Light Mode" and st.session_state["theme"] != "Light":
    st.session_state["theme"] = "Light"
    st.success("Theme changed to Light Mode. Some elements may re-render.")

st.markdown("---")

# 2. Database Backup & Restore Panel
st.subheader("💾 Backup and Recovery Management")
col_b1, col_b2 = st.columns(2)

with col_b1:
    st.markdown("#### Create New Backup")
    st.markdown("Creates a timestamped snapshot of the current tasks and activity databases.")
    if st.button("🚀 Execute System Backup", use_container_width=True):
        backup_task = storage.create_backup(config.TASKS_FILE)
        backup_history = storage.create_backup(config.HISTORY_FILE)
        
        if backup_task and backup_history:
            history_manager.log_activity(
                task_id=None,
                action=constants.ACTION_BACKUP,
                old_value=None,
                new_value={"tasks_backup": os.path.basename(backup_task), "history_backup": os.path.basename(backup_history)},
                username="User"
            )
            st.success("Backup successfully completed!")
            st.markdown(f"- **Tasks Snapshot:** `{os.path.basename(backup_task)}`\n- **History Snapshot:** `{os.path.basename(backup_history)}`")
        else:
            st.error("Failed to generate backup files. See logs for details.")

with col_b2:
    st.markdown("#### Restore System State")
    backups_list = storage.list_backups()
    
    if not backups_list:
        st.info("No backups found in the backups directory.")
    else:
        # Filter task backups and history backups
        task_backups = [b for b in backups_list if "tasks_backup_" in b["name"]]
        hist_backups = [b for b in backups_list if "history_backup_" in b["name"]]
        
        selected_tb = st.selectbox("Select Tasks Backup File", [b["name"] for b in task_backups])
        
        # Try matching history backup timestamp with selected tasks backup timestamp
        matched_hb_name = None
        if selected_tb:
            # Extract timestamp: e.g. tasks_backup_20260714_140412.json -> 20260714_140412
            ts_parts = selected_tb.replace("tasks_backup_", "").replace(".json", "")
            for hb in hist_backups:
                if ts_parts in hb["name"]:
                    matched_hb_name = hb["name"]
                    break
        
        if matched_hb_name:
            st.info(f"Matched History log backup found: `{matched_hb_name}`")
        else:
            matched_hb_name = st.selectbox("Select History Backup File Manually", [b["name"] for b in hist_backups])

        if st.button("🔄 Restore Database Snapshot", use_container_width=True, type="secondary"):
            # Execute restore
            tb_path = os.path.join(config.BACKUP_DIR, selected_tb)
            hb_path = os.path.join(config.BACKUP_DIR, matched_hb_name) if matched_hb_name else None
            
            t_success = storage.restore_backup(tb_path, config.TASKS_FILE)
            h_success = False
            if hb_path:
                h_success = storage.restore_backup(hb_path, config.HISTORY_FILE)
                
            if t_success:
                history_manager.log_activity(
                    task_id=None,
                    action=constants.ACTION_RESTORE,
                    old_value={"restored_from": selected_tb},
                    new_value=None,
                    username="User"
                )
                st.success("Tasks database restored successfully!")
                if h_success:
                    st.info("Audit log history restored successfully!")
                st.balloons()
            else:
                st.error("Failed to restore databases.")

st.markdown("---")

# 3. Export / Import Data Panel
st.subheader("📥 Export / Import Database State")
col_exp, col_imp = st.columns(2)

with col_exp:
    st.markdown("#### Export Entire Project")
    st.markdown("Download all active tasks and history log databases as a single JSON file.")
    
    export_payload = task_service.export_data()
    payload_str = json.dumps(export_payload, indent=4)
    
    st.download_button(
        label="📥 Download JSON Export",
        data=payload_str,
        file_name="todo_antigravity_export.json",
        mime="application/json",
        use_container_width=True
    )

with col_imp:
    st.markdown("#### Import Entire Project")
    st.markdown("Upload a previous JSON export file to restore or load another database.")
    
    uploaded_file = st.file_uploader("Choose JSON Export File", type=["json"])
    
    if uploaded_file is not None:
        try:
            import_data = json.load(uploaded_file)
            if st.button("🚀 Upload & Overwrite Database", use_container_width=True, type="secondary"):
                success, msg = task_service.import_data(import_data, username="User")
                if success:
                    st.success(msg)
                    st.balloons()
                else:
                    st.error(msg)
        except Exception as e:
            st.error(f"Invalid file format: {e}")

st.markdown("---")

# 4. Dangerous Operations (Factory Reset)
st.subheader("🚨 Danger Zone")
st.markdown("These operations are destructive. Be very careful.")

col_d1, col_d2 = st.columns(2)
with col_d1:
    if st.button("⚠️ Factory Reset tasks.json", use_container_width=True, type="secondary"):
        st.session_state["confirm_reset_tasks"] = True
        
    if st.session_state.get("confirm_reset_tasks", False):
        st.error("Are you absolutely sure? This will delete all tasks permanently.")
        rcol1, rcol2 = st.columns(2)
        with rcol1:
            if st.button("Yes, Clear Tasks", key="btn_confirm_t", type="primary", use_container_width=True):
                success = task_service.clear_all_tasks("User")
                if success:
                    st.success("Tasks database successfully cleared!")
                st.session_state["confirm_reset_tasks"] = False
                st.rerun()
        with rcol2:
            if st.button("Cancel", key="btn_cancel_t", use_container_width=True):
                st.session_state["confirm_reset_tasks"] = False
                st.rerun()

with col_d2:
    if st.button("⚠️ Factory Reset history.json", use_container_width=True, type="secondary"):
        st.session_state["confirm_reset_hist"] = True
        
    if st.session_state.get("confirm_reset_hist", False):
        st.error("Are you absolutely sure? This will delete all history audit logs permanently.")
        hcol1, hcol2 = st.columns(2)
        with hcol1:
            if st.button("Yes, Clear History", key="btn_confirm_h", type="primary", use_container_width=True):
                success = history_manager.clear_history()
                if success:
                    st.success("History database successfully cleared!")
                st.session_state["confirm_reset_hist"] = False
                st.rerun()
        with hcol2:
            if st.button("Cancel", key="btn_cancel_h", use_container_width=True):
                st.session_state["confirm_reset_hist"] = False
                st.rerun()
