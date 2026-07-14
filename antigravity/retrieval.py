"""
Retrieval engine for finding and ranking tasks.
Includes strict field filters, keyword search, and simulated semantic similarity using TF-IDF.
"""
import re
import math
from typing import List, Dict, Any, Tuple
from models.task_model import Task
import constants
from logger import logger

class TaskRetrievalEngine:
    """
    Search and retrieval system for tasks.
    Supports attribute filtering, string keywords, and TF-IDF semantic ranking.
    """
    def __init__(self, tasks: List[Task]):
        self.tasks = tasks

    def filter_by_fields(
        self,
        task_id: str = None,
        priority: str = None,
        status: str = None,
        category: str = None,
        due_date: str = None,
        tag: str = None
    ) -> List[Task]:
        """
        Filter tasks by exact attribute values.
        """
        results = self.tasks.copy()
        
        if task_id:
            results = [t for t in results if t.id == task_id]
        if priority:
            results = [t for t in results if t.priority.lower() == priority.lower()]
        if status:
            results = [t for t in results if t.status.lower() == status.lower()]
        if category:
            results = [t for t in results if t.category.lower() == category.lower()]
        if due_date:
            results = [t for t in results if t.due_date == due_date]
        if tag:
            results = [t for t in results if any(tag.lower() == tg.lower() for tg in t.tags)]
            
        return results

    def get_recent_tasks(self, limit: int = 5) -> List[Task]:
        """Get tasks sorted by creation date, newest first."""
        # Sort by iso format datetime
        sorted_tasks = sorted(self.tasks, key=lambda t: t.created_at, reverse=True)
        return sorted_tasks[:limit]

    def get_pending_tasks(self) -> List[Task]:
        """Return all tasks with Pending or In Progress status."""
        return [t for t in self.tasks if t.status != constants.STATUS_COMPLETED]

    def get_completed_tasks(self) -> List[Task]:
        """Return all completed tasks."""
        return [t for t in self.tasks if t.status == constants.STATUS_COMPLETED]

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize and lowercase clean text."""
        if not text:
            return []
        text = text.lower()
        # Keep alphanumeric characters
        return re.findall(r"\w+", text)

    def _get_document_text(self, task: Task) -> str:
        """Combine task properties into a single text blob for indexing."""
        parts = [
            task.title,
            task.description,
            task.category,
            task.priority,
            task.status,
            " ".join(task.tags)
        ]
        return " ".join(parts)

    def search_keyword(self, keyword: str) -> List[Task]:
        """
        Simple keyword string search matching text occurrences.
        """
        if not keyword:
            return self.tasks
            
        cleaned_kw = keyword.strip().lower()
        results = []
        for task in self.tasks:
            text = self._get_document_text(task).lower()
            if cleaned_kw in text:
                results.append(task)
        return results

    def search_semantic(self, query: str) -> List[Tuple[Task, float]]:
        """
        Simulate semantic matching using TF-IDF vector ranking.
        Returns a list of tuples containing (Task, similarity_score).
        """
        if not query or not self.tasks:
            return [(t, 0.0) for t in self.tasks]

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return [(t, 0.0) for t in self.tasks]

        # 1. Tokenize all tasks (documents)
        documents = [self._tokenize(self._get_document_text(t)) for t in self.tasks]
        num_docs = len(self.tasks)

        # 2. Compute IDF for all query tokens
        idf = {}
        for token in set(query_tokens):
            docs_with_token = sum(1 for doc in documents if token in doc)
            # Smooth IDF calculation
            idf[token] = math.log((num_docs + 1) / (docs_with_token + 1)) + 1.0

        # 3. Compute query vector
        query_tf = {}
        for token in query_tokens:
            query_tf[token] = query_tf.get(token, 0) + 1
        
        query_vector = {}
        query_norm = 0.0
        for token in set(query_tokens):
            # tf * idf
            query_vector[token] = query_tf[token] * idf[token]
            query_norm += query_vector[token] ** 2
        query_norm = math.sqrt(query_norm)

        # 4. Compute document vectors and similarity scores
        scored_tasks = []
        for idx, task in enumerate(self.tasks):
            doc = documents[idx]
            if not doc:
                scored_tasks.append((task, 0.0))
                continue

            # Term frequency in document
            doc_tf = {}
            for token in doc:
                if token in query_vector:
                    doc_tf[token] = doc_tf.get(token, 0) + 1

            # Compute TF-IDF document weights and dot product
            dot_product = 0.0
            doc_norm = 0.0
            
            # Compute document norm for all words in document
            all_doc_tf = {}
            for token in doc:
                all_doc_tf[token] = all_doc_tf.get(token, 0) + 1
                
            # We estimate standard term weights using document terms
            for token, tf_val in all_doc_tf.items():
                token_idf = idf.get(token, 1.0)  # default if not in query
                doc_weight = tf_val * token_idf
                doc_norm += doc_weight ** 2
                
                # If term is in query, add to dot product
                if token in query_vector:
                    dot_product += query_vector[token] * doc_weight

            doc_norm = math.sqrt(doc_norm)

            # Cosine similarity
            if query_norm > 0 and doc_norm > 0:
                score = dot_product / (query_norm * doc_norm)
            else:
                score = 0.0

            scored_tasks.append((task, round(score, 4)))

        # Sort by similarity score descending
        scored_tasks.sort(key=lambda x: x[1], reverse=True)
        return scored_tasks
