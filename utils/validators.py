"""
Input validation utilities for tasks.
"""
from datetime import datetime, date
from typing import List, Dict, Any, Optional
import constants
from logger import logger

def validate_task_title(title: str) -> str:
    """
    Validate that task title is not empty.
    
    :param title: Title of the task.
    :return: Sanitized title string.
    :raises ValueError: If title is empty or invalid.
    """
    if not title or not title.strip():
        raise ValueError("Task title cannot be empty or blank.")
    return title.strip()

def validate_due_date(due_date_str: str, allow_past: bool = False) -> str:
    """
    Validate due date format (YYYY-MM-DD) and optional check for past dates.
    
    :param due_date_str: Due date in YYYY-MM-DD format.
    :param allow_past: True to bypass checking if the date is in the past.
    :return: Normalized due date string.
    :raises ValueError: If due date format is invalid or in the past.
    """
    try:
        dt = datetime.strptime(due_date_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Due date must be in YYYY-MM-DD format.")
        
    if not allow_past and dt < date.today():
        raise ValueError("Due date cannot be in the past.")
        
    return due_date_str

def validate_priority(priority: str) -> str:
    """
    Validate priority value.
    
    :param priority: Priority value.
    :return: Validated priority.
    :raises ValueError: If priority is invalid.
    """
    if priority not in constants.PRIORITIES:
        raise ValueError(f"Invalid priority: '{priority}'. Must be one of {constants.PRIORITIES}.")
    return priority

def validate_category(category: str) -> str:
    """
    Validate category value.
    
    :param category: Category value.
    :return: Validated category.
    :raises ValueError: If category is invalid.
    """
    if category not in constants.CATEGORIES:
        raise ValueError(f"Invalid category: '{category}'. Must be one of {constants.CATEGORIES}.")
    return category

def validate_status(status: str) -> str:
    """
    Validate status value.
    
    :param status: Status value.
    :return: Validated status.
    :raises ValueError: If status is invalid.
    """
    if status not in constants.STATUSES:
        raise ValueError(f"Invalid status: '{status}'. Must be one of {constants.STATUSES}.")
    return status

def check_duplicate_task(title: str, due_date: str, existing_tasks: List[Dict[str, Any]], exclude_id: Optional[str] = None) -> bool:
    """
    Check if a task with the same title and due date already exists.
    
    :param title: Task title to check.
    :param due_date: Task due date to check.
    :param existing_tasks: List of raw tasks dictionaries.
    :param exclude_id: ID to exclude (used for updates).
    :return: True if duplicate is found, False otherwise.
    """
    cleaned_title = title.strip().lower()
    for task in existing_tasks:
        if exclude_id and task.get("id") == exclude_id:
            continue
        if task.get("title", "").strip().lower() == cleaned_title and task.get("due_date") == due_date:
            return True
    return False
