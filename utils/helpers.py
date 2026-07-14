"""
UI and date helper functions for the To-Do List Application.
"""
import os
import streamlit as st
from datetime import datetime, date
from typing import List, Dict, Any
import constants
from logger import logger

def inject_custom_css():
    """
    Reads the style.css asset and injects it into the Streamlit app.
    """
    css_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "style.css")
    if os.path.exists(css_path):
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                css_content = f.read()
            st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        except Exception as e:
            logger.error(f"Error reading style.css: {e}")
    else:
        logger.warning("style.css not found, skipping injection.")

def format_date_str(date_str: str, format_pattern: str = "%b %d, %Y") -> str:
    """
    Format YYYY-MM-DD date string into a friendly readable string.
    
    :param date_str: YYYY-MM-DD formatted date string.
    :param format_pattern: Desired readable date pattern.
    :return: Formatted readable date.
    """
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d").date()
        return dt.strftime(format_pattern)
    except Exception:
        return date_str

def format_timestamp(iso_ts: str, format_pattern: str = "%Y-%m-%d %I:%M %p") -> str:
    """
    Format ISO timestamp into a friendly readable string.
    
    :param iso_ts: ISO timestamp.
    :param format_pattern: Desired readable datetime pattern.
    :return: Formatted readable datetime.
    """
    try:
        dt = datetime.fromisoformat(iso_ts)
        return dt.strftime(format_pattern)
    except Exception:
        return iso_ts

def get_badge_html(label: str, bg_color: str, text_color: str = "#FFFFFF") -> str:
    """
    Generate HTML for a styled colored badge.
    """
    return f'<span class="badge" style="background-color: {bg_color}; color: {text_color};">{label}</span>'

def get_status_badge(status: str) -> str:
    """
    Get styled HTML badge for task status.
    """
    color = constants.COLOR_MAP.get(status, "#7F8C8D")
    return get_badge_html(status, color)

def get_priority_badge(priority: str) -> str:
    """
    Get styled HTML badge for task priority.
    """
    color = constants.COLOR_MAP.get(priority, "#7F8C8D")
    return get_badge_html(priority, color)

def get_category_with_icon(category: str) -> str:
    """
    Get category string prefixed with its icon.
    """
    icon = constants.CATEGORY_ICONS.get(category, "📁")
    return f"{icon} {category}"

def calculate_completion_percentage(tasks: List[Dict[str, Any]]) -> float:
    """
    Calculate the percentage of completed tasks.
    
    :param tasks: List of tasks.
    :return: Percentage of tasks completed.
    """
    if not tasks:
        return 0.0
    completed_count = sum(1 for t in tasks if t.get("status") == constants.STATUS_COMPLETED)
    return round((completed_count / len(tasks)) * 100, 1)

def get_days_remaining(due_date_str: str) -> int:
    """
    Get number of days remaining until due date. Negative if past due.
    """
    try:
        due_dt = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        today = date.today()
        return (due_dt - today).days
    except Exception:
        return 0
