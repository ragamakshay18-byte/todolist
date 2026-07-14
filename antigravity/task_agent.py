"""
Rule-based NLP Task Agent that parses natural language command strings.
Interprets intents like adding, finding, completing, and deleting tasks.
"""
import re
from datetime import date, timedelta
from typing import Dict, Any, Tuple, Optional, List
from models.task_model import Task
import constants
from logger import logger

class TaskAgent:
    """
    TaskAgent processes user conversational requests and translates them
    into structured database actions or query searches.
    """
    def __init__(self):
        pass

    def parse_intent(self, text: str) -> Dict[str, Any]:
        """
        Analyze text to extract action intent and variables.
        Supported intents: 'add', 'search', 'complete', 'delete', 'help'
        """
        cleaned = text.strip().lower()
        
        # Help check
        if cleaned in ("help", "hi", "hello", "what can you do", "commands"):
            return {
                "action": "help",
                "params": {},
                "message": (
                    "I am the Antigravity Agent! I can help you manage tasks.\n\n"
                    "**Supported Commands:**\n"
                    "- **Add a task:** `add buy milk tomorrow priority high` or `create write report due 2026-07-20 category work`\n"
                    "- **Search tasks:** `find shopping` or `search high priority tasks`\n"
                    "- **Complete a task:** `complete buy milk` or `finish write report`\n"
                    "- **Delete a task:** `delete task buy milk` or `remove write report`"
                )
            }

        # Check for Add intent
        if cleaned.startswith(("add ", "create ", "new ", "make ")):
            return self._parse_add_intent(text)
            
        # Check for Complete intent
        if cleaned.startswith(("complete ", "finish ", "done ", "check ")):
            target = re.sub(r"^(complete|finish|done|check)\s+", "", text, flags=re.IGNORECASE).strip()
            return {
                "action": "complete",
                "params": {"target": target},
                "message": f"I will look for tasks matching '{target}' to mark as Completed."
            }

        # Check for Delete intent
        if cleaned.startswith(("delete ", "remove ", "destroy ", "erase ")):
            target = re.sub(r"^(delete|remove|destroy|erase)\s+(task\s+)?", "", text, flags=re.IGNORECASE).strip()
            return {
                "action": "delete",
                "params": {"target": target},
                "message": f"I will search for tasks matching '{target}' to delete."
            }

        # Default to search/retrieval
        search_target = re.sub(r"^(find|search|get|retrieve|show)\s+", "", text, flags=re.IGNORECASE).strip()
        return {
            "action": "search",
            "params": {"query": search_target},
            "message": f"Searching for tasks containing '{search_target}'..."
        }

    def _parse_add_intent(self, text: str) -> Dict[str, Any]:
        """
        Parse details for adding a task.
        Example: "add buy milk tomorrow priority high category shopping"
        """
        # Strip action prefix
        raw_body = re.sub(r"^(add|create|new|make)\s+", "", text, flags=re.IGNORECASE).strip()
        
        # Defaults
        title = raw_body
        due_date_str = date.today().isoformat()
        priority = "Medium"
        category = "Other"
        tags: List[str] = []

        # Extract priority (high, medium, low)
        priority_match = re.search(r"\b(priority\s+)?(high|medium|low)\b", raw_body, re.IGNORECASE)
        if priority_match:
            p_val = priority_match.group(2).capitalize()
            if p_val in constants.PRIORITIES:
                priority = p_val
            # Remove from title string
            raw_body = raw_body.replace(priority_match.group(0), "")

        # Extract category (work, personal, shopping, health, finance, other)
        categories_pattern = "|".join([c.lower() for c in constants.CATEGORIES])
        category_match = re.search(rf"\b(category\s+)?({categories_pattern})\b", raw_body, re.IGNORECASE)
        if category_match:
            c_val = category_match.group(2).capitalize()
            if c_val in constants.CATEGORIES:
                category = c_val
            # Remove from title string
            raw_body = raw_body.replace(category_match.group(0), "")

        # Extract date keywords (today, tomorrow, next week, or YYYY-MM-DD)
        date_iso_match = re.search(r"\b\d{4}-\d{2}-\d{2}\b", raw_body)
        if date_iso_match:
            due_date_str = date_iso_match.group(0)
            raw_body = raw_body.replace(date_iso_match.group(0), "")
        else:
            # Check keywords
            if re.search(r"\btomorrow\b", raw_body, re.IGNORECASE):
                due_date_str = (date.today() + timedelta(days=1)).isoformat()
                raw_body = re.sub(r"\btomorrow\b", "", raw_body, flags=re.IGNORECASE)
            elif re.search(r"\bnext week\b", raw_body, re.IGNORECASE):
                due_date_str = (date.today() + timedelta(days=7)).isoformat()
                raw_body = re.sub(r"\bnext week\b", "", raw_body, flags=re.IGNORECASE)
            elif re.search(r"\btoday\b", raw_body, re.IGNORECASE):
                due_date_str = date.today().isoformat()
                raw_body = re.sub(r"\btoday\b", "", raw_body, flags=re.IGNORECASE)

        # Clean tags if there are words with hashes (e.g. #groceries)
        hash_tags = re.findall(r"#(\w+)", raw_body)
        if hash_tags:
            tags.extend(hash_tags)
            raw_body = re.sub(r"#\w+", "", raw_body)

        # Clean title
        title = re.sub(r"\s+", " ", raw_body).strip()
        # Strip trailing prepositions/connectors
        title = re.sub(r"\s+(due|in|by|for)$", "", title, flags=re.IGNORECASE).strip()

        if not title:
            title = "Agent Scheduled Task"

        return {
            "action": "add",
            "params": {
                "title": title,
                "priority": priority,
                "category": category,
                "due_date": due_date_str,
                "tags": tags
            },
            "message": f"I parsed an ADD task request:\n- **Title:** {title}\n- **Priority:** {priority}\n- **Category:** {category}\n- **Due Date:** {due_date_str}\n- **Tags:** {', '.join(tags) if tags else 'None'}"
        }
