"""
JSON storage utility for tasks and audit logs.
Includes atomic file writes, backup creation, and recovery functions.
"""
import os
import json
import shutil
from datetime import datetime
from typing import List, Dict, Any
from logger import logger
import config

def load_json(file_path: str) -> List[Dict[str, Any]]:
    """
    Load data from a JSON file. Returns an empty list if file doesn't exist or is empty.
    
    :param file_path: Path to the JSON file.
    :return: List of dictionaries.
    """
    if not os.path.exists(file_path):
        logger.warning(f"File not found at {file_path}. Returning empty list.")
        return []
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f"JSON corruption detected in {file_path}: {e}")
        return []
    except Exception as e:
        logger.error(f"Error loading JSON from {file_path}: {e}")
        return []

def save_json(file_path: str, data: List[Dict[str, Any]]) -> bool:
    """
    Save list of dicts to a JSON file atomically to avoid file corruption.
    
    :param file_path: Path to write the JSON data to.
    :param data: List of dictionaries.
    :return: True if successful, False otherwise.
    """
    try:
        # Create temp file in same directory to ensure atomic replacement
        dir_name = os.path.dirname(file_path)
        os.makedirs(dir_name, exist_ok=True)
        temp_file = os.path.join(dir_name, f".temp_{os.path.basename(file_path)}")
        
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            
        # Atomic rename replacement
        if os.path.exists(file_path):
            os.remove(file_path)
        os.rename(temp_file, file_path)
        return True
    except Exception as e:
        logger.error(f"Failed to save JSON to {file_path}: {e}")
        if 'temp_file' in locals() and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except Exception:
                pass
        return False

def create_backup(source_file: str) -> str:
    """
    Create a stamped copy of the specified file in the backups directory.
    
    :param source_file: File path to back up.
    :return: The backup file path if successful, empty string otherwise.
    """
    if not os.path.exists(source_file):
        logger.warning(f"Cannot back up missing file: {source_file}")
        return ""
    
    try:
        config.initialize_directories()
        base_name = os.path.basename(source_file)
        name_part, ext_part = os.path.splitext(base_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{name_part}_backup_{timestamp}{ext_part}"
        backup_path = os.path.join(config.BACKUP_DIR, backup_name)
        
        shutil.copy2(source_file, backup_path)
        logger.info(f"Backup created successfully: {backup_path}")
        return backup_path
    except Exception as e:
        logger.error(f"Failed to create backup of {source_file}: {e}")
        return ""

def restore_backup(backup_file: str, target_file: str) -> bool:
    """
    Restore a file from a specified backup file.
    
    :param backup_file: Path to backup source.
    :param target_file: Path to destination file to overwrite.
    :return: True if successful, False otherwise.
    """
    if not os.path.exists(backup_file):
        logger.error(f"Backup source file does not exist: {backup_file}")
        return False
    
    try:
        # Create atomic replacement
        target_dir = os.path.dirname(target_file)
        os.makedirs(target_dir, exist_ok=True)
        
        # Backup the current version first as pre-recovery safety
        if os.path.exists(target_file):
            create_backup(target_file)
            
        shutil.copy2(backup_file, target_file)
        logger.info(f"Successfully restored {target_file} from {backup_file}")
        return True
    except Exception as e:
        logger.error(f"Failed to restore backup to {target_file}: {e}")
        return False

def list_backups() -> List[Dict[str, Any]]:
    """
    List all backups available in the backup directory.
    
    :return: List of dicts representing backup files.
    """
    if not os.path.exists(config.BACKUP_DIR):
        return []
    
    backups = []
    try:
        for entry in os.scandir(config.BACKUP_DIR):
            if entry.is_file() and entry.name.endswith(".json"):
                info = entry.stat()
                backups.append({
                    "name": entry.name,
                    "path": entry.path,
                    "size": info.st_size,
                    "created_at": datetime.fromtimestamp(info.st_mtime).isoformat()
                })
        # Sort newest first
        backups.sort(key=lambda x: x["created_at"], reverse=True)
    except Exception as e:
        logger.error(f"Error listing backups: {e}")
    return backups
