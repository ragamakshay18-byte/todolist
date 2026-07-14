"""
Activity tracking/history manager for the To-Do List Application.
Manages reading, writing, filtering, and exporting of the audit history trail.
"""
from typing import List, Dict, Any, Optional
import os
import pandas as pd
from models.task_model import HistoryItem
import utils.storage as storage
import config
from logger import logger
import constants

def load_history() -> List[Dict[str, Any]]:
    """
    Load all history logs from history.json.
    
    :return: List of history dictionaries.
    """
    return storage.load_json(config.HISTORY_FILE)

def log_activity(
    task_id: Optional[str],
    action: str,
    old_value: Optional[Dict[str, Any]] = None,
    new_value: Optional[Dict[str, Any]] = None,
    username: str = "User"
) -> bool:
    """
    Append an action audit log entry to the history database.
    
    :param task_id: The ID of the affected task.
    :param action: The type of operation (e.g. Created, Updated, Completed).
    :param old_value: Pre-operation state representation of the task if applicable.
    :param new_value: Post-operation state representation of the task if applicable.
    :param username: The username of the initiator.
    :return: True if successfully logged, False otherwise.
    """
    try:
        history_list = load_history()
        
        # Create models
        item = HistoryItem(
            task_id=task_id,
            action=action,
            old_value=old_value,
            new_value=new_value,
            username=username
        )
        
        history_list.append(item.to_dict())
        
        # Save history log
        success = storage.save_json(config.HISTORY_FILE, history_list)
        if success:
            logger.debug(f"History Log: [{action}] task={task_id} by={username}")
        else:
            logger.error("Failed to write to history file")
        return success
    except Exception as e:
        logger.error(f"Error logging activity: {e}")
        return False

def clear_history() -> bool:
    """
    Delete all logs and reset history.json to empty list.
    
    :return: True if successful.
    """
    try:
        success = storage.save_json(config.HISTORY_FILE, [])
        if success:
            log_activity(None, constants.ACTION_CLEARED, None, None, "User")
            logger.info("Audit log history cleared.")
        return success
    except Exception as e:
        logger.error(f"Failed to clear history log: {e}")
        return False

def export_history_to_csv() -> str:
    """
    Export all history logs to a CSV string.
    
    :return: String of CSV formatted history log.
    """
    history_items = load_history()
    if not history_items:
        return ""
    
    try:
        df = pd.DataFrame(history_items)
        # Flatten dictionary columns or clean up format if they exist
        if "old_value" in df.columns:
            df["old_value"] = df["old_value"].apply(lambda x: str(x) if x else "")
        if "new_value" in df.columns:
            df["new_value"] = df["new_value"].apply(lambda x: str(x) if x else "")
        return df.to_csv(index=False)
    except Exception as e:
        logger.error(f"Failed to export history to CSV: {e}")
        return ""
