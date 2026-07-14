"""
Data models for the Antigravity To-Do List Application.
Defines Pydantic models for Task and HistoryItem structures.
"""
from datetime import datetime
from typing import List, Optional
from uuid import uuid4
from pydantic import BaseModel, Field

class Task(BaseModel):
    """
    Task domain model representing a single to-do task.
    """
    id: str = Field(default_factory=lambda: str(uuid4()))
    title: str
    description: str = ""
    priority: str = "Medium"
    category: str = "Other"
    due_date: str  # Format: YYYY-MM-DD
    reminder: bool = False
    tags: List[str] = Field(default_factory=list)
    status: str = "Pending"
    created_at: str = Field(default_factory=lambda: datetime.now().replace(microsecond=0).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now().replace(microsecond=0).isoformat())

    def update_timestamp(self):
        """Update the updated_at timestamp to current time."""
        self.updated_at = datetime.now().replace(microsecond=0).isoformat()

    def to_dict(self) -> dict:
        """Serialize Task to a dictionary."""
        return self.model_dump()

    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        """Deserialize dictionary to a Task instance."""
        return cls.model_validate(data)

class HistoryItem(BaseModel):
    """
    HistoryItem model representing an action taken on a task or database.
    """
    id: str = Field(default_factory=lambda: str(uuid4()))
    task_id: Optional[str] = None
    action: str
    old_value: Optional[dict] = None
    new_value: Optional[dict] = None
    timestamp: str = Field(default_factory=lambda: datetime.now().replace(microsecond=0).isoformat())
    username: str = "User"

    def to_dict(self) -> dict:
        """Serialize HistoryItem to a dictionary."""
        return self.model_dump()

    @classmethod
    def from_dict(cls, data: dict) -> 'HistoryItem':
        """Deserialize dictionary to a HistoryItem instance."""
        return cls.model_validate(data)
