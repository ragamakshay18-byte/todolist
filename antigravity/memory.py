"""
Memory state manager for the Antigravity agent system.
Stores conversation turns, search preferences, and workflow states.
"""
from typing import List, Dict, Any

class AgentMemory:
    """
    Manages session-based state and interaction history for the task agent.
    """
    def __init__(self, limit: int = 20):
        self.limit = limit
        self.conversations: List[Dict[str, Any]] = []
        self.last_query: str = ""
        self.last_results_count: int = 0

    def add_interaction(self, role: str, message: str, metadata: Dict[str, Any] = None):
        """
        Record a conversation message turn.
        
        :param role: The sender role ('user', 'assistant', 'system').
        :param message: The message text.
        :param metadata: Optional extra attributes.
        """
        metadata = metadata or {}
        self.conversations.append({
            "role": role,
            "message": message,
            "metadata": metadata
        })
        # Keep buffer within limits
        if len(self.conversations) > self.limit:
            self.conversations.pop(0)

    def set_last_search(self, query: str, results_count: int):
        """Update last search criteria."""
        self.last_query = query
        self.last_results_count = results_count

    def clear(self):
        """Reset memory."""
        self.conversations = []
        self.last_query = ""
        self.last_results_count = 0

    def get_history(self) -> List[Dict[str, Any]]:
        """Return history logs."""
        return self.conversations
