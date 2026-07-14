"""
Repository layer to implement CRUD operations on tasks stored in tasks.json.
Decouples domain models from file storage.
"""
from typing import List, Optional, Dict, Any
import os
from models.task_model import Task
import utils.storage as storage
import config
from logger import logger

class TaskRepository:
    """
    Data Repository handling storage, retrieval and modifications of Task objects.
    """
    def __init__(self):
        config.initialize_directories()
        self.file_path = config.TASKS_FILE

    def get_all_raw(self) -> List[Dict[str, Any]]:
        """
        Load tasks as a list of raw dictionaries directly from storage.
        """
        return storage.load_json(self.file_path)

    def save_all_raw(self, data: List[Dict[str, Any]]) -> bool:
        """
        Save raw list of task dictionaries to JSON.
        """
        return storage.save_json(self.file_path, data)

    def get_all_tasks(self) -> List[Task]:
        """
        Retrieve all tasks deserialized as Task model objects.
        """
        raw_list = self.get_all_raw()
        tasks = []
        for raw in raw_list:
            try:
                tasks.append(Task.from_dict(raw))
            except Exception as e:
                logger.error(f"Failed to parse task dictionary into Task object: {raw}. Error: {e}")
        return tasks

    def get_task_by_id(self, task_id: str) -> Optional[Task]:
        """
        Find a specific task by its unique ID.
        """
        tasks = self.get_all_tasks()
        for task in tasks:
            if task.id == task_id:
                return task
        return None

    def add_task(self, task: Task) -> bool:
        """
        Add a new Task to the JSON database.
        """
        tasks = self.get_all_tasks()
        tasks.append(task)
        raw_list = [t.to_dict() for t in tasks]
        return self.save_all_raw(raw_list)

    def update_task(self, updated_task: Task) -> bool:
        """
        Update an existing Task in the JSON database.
        """
        tasks = self.get_all_tasks()
        found = False
        for idx, task in enumerate(tasks):
            if task.id == updated_task.id:
                updated_task.update_timestamp()
                tasks[idx] = updated_task
                found = True
                break
                
        if not found:
            logger.warning(f"Attempted to update non-existent task: {updated_task.id}")
            return False
            
        raw_list = [t.to_dict() for t in tasks]
        return self.save_all_raw(raw_list)

    def delete_task(self, task_id: str) -> bool:
        """
        Remove a task by its unique ID.
        """
        tasks = self.get_all_tasks()
        filtered_tasks = [t for t in tasks if t.id != task_id]
        
        if len(filtered_tasks) == len(tasks):
            logger.warning(f"Task to delete not found: {task_id}")
            return False
            
        raw_list = [t.to_dict() for t in filtered_tasks]
        return self.save_all_raw(raw_list)

    def delete_all_tasks(self) -> bool:
        """
        Reset tasks database by writing an empty list.
        """
        return self.save_all_raw([])
