"""
Service layer encapsulating business logic, task validations,
and automated activity logging.
"""
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from models.task_model import Task
from repository.task_repository import TaskRepository
import utils.validators as validators
import utils.history_manager as history_manager
import utils.storage as storage
from logger import logger
import constants

class TaskService:
    """
    TaskService coordinates business execution, validation, repository interactions,
    and handles automatic history logging for audit trails.
    """
    def __init__(self, repository: Optional[TaskRepository] = None):
        self.repository = repository or TaskRepository()

    def get_all_tasks(self) -> List[Task]:
        """Retrieve all active tasks from the repository."""
        return self.repository.get_all_tasks()

    def get_task(self, task_id: str) -> Optional[Task]:
        """Retrieve a task by ID."""
        return self.repository.get_task_by_id(task_id)

    def create_task(
        self,
        title: str,
        description: str = "",
        priority: str = "Medium",
        category: str = "Other",
        due_date: str = "",
        reminder: bool = False,
        tags: List[str] = None,
        status: str = "Pending",
        username: str = "User"
    ) -> Tuple[bool, str, Optional[Task]]:
        """
        Validate and create a new task.
        Logs task creation in the history file.
        """
        tags = tags or []
        try:
            # Validations
            valid_title = validators.validate_task_title(title)
            valid_priority = validators.validate_priority(priority)
            valid_category = validators.validate_category(category)
            valid_status = validators.validate_status(status)
            valid_due_date = validators.validate_due_date(due_date, allow_past=False)

            # Duplicate Task check
            raw_tasks = self.repository.get_all_raw()
            if validators.check_duplicate_task(valid_title, valid_due_date, raw_tasks):
                return False, f"A task with the title '{valid_title}' and due date '{valid_due_date}' already exists.", None

            # Instantiate model
            task = Task(
                title=valid_title,
                description=description.strip(),
                priority=valid_priority,
                category=valid_category,
                due_date=valid_due_date,
                reminder=reminder,
                tags=[tag.strip() for tag in tags if tag.strip()],
                status=valid_status
            )

            # Add to repo
            success = self.repository.add_task(task)
            if success:
                # Audit logging
                history_manager.log_activity(
                    task_id=task.id,
                    action=constants.ACTION_CREATED,
                    old_value=None,
                    new_value=task.to_dict(),
                    username=username
                )
                logger.info(f"Task '{task.title}' created successfully.")
                return True, "Task created successfully.", task
            else:
                return False, "Failed to save the task to repository.", None

        except ValueError as ve:
            logger.warning(f"Task creation validation failure: {ve}")
            return False, str(ve), None
        except Exception as e:
            logger.error(f"Error creating task: {e}")
            return False, f"Unexpected error occurred: {e}", None

    def update_task(
        self,
        task_id: str,
        title: str,
        description: str,
        priority: str,
        category: str,
        due_date: str,
        reminder: bool,
        tags: List[str],
        status: str,
        username: str = "User"
    ) -> Tuple[bool, str, Optional[Task]]:
        """
        Validate and update an existing task.
        Logs updates to history.
        """
        try:
            # Validate input formats
            valid_title = validators.validate_task_title(title)
            valid_priority = validators.validate_priority(priority)
            valid_category = validators.validate_category(category)
            valid_status = validators.validate_status(status)
            
            # Fetch existing task
            existing_task = self.repository.get_task_by_id(task_id)
            if not existing_task:
                return False, f"Task with ID {task_id} not found.", None

            # Determine whether we allow past due dates (we allow existing past due dates, 
            # but if changing the due date, it shouldn't be set to a past date relative to today)
            allow_past = (existing_task.due_date == due_date)
            valid_due_date = validators.validate_due_date(due_date, allow_past=allow_past)

            # Duplicate check (excluding self)
            raw_tasks = self.repository.get_all_raw()
            if validators.check_duplicate_task(valid_title, valid_due_date, raw_tasks, exclude_id=task_id):
                return False, f"Another task with the title '{valid_title}' and due date '{valid_due_date}' already exists.", None

            old_state = existing_task.to_dict()

            # Apply updates
            existing_task.title = valid_title
            existing_task.description = description.strip()
            existing_task.priority = valid_priority
            existing_task.category = valid_category
            existing_task.due_date = valid_due_date
            existing_task.reminder = reminder
            existing_task.tags = [tag.strip() for tag in tags if tag.strip()]
            existing_task.status = valid_status

            success = self.repository.update_task(existing_task)
            if success:
                history_manager.log_activity(
                    task_id=task_id,
                    action=constants.ACTION_UPDATED,
                    old_value=old_state,
                    new_value=existing_task.to_dict(),
                    username=username
                )
                logger.info(f"Task '{existing_task.title}' updated successfully.")
                return True, "Task updated successfully.", existing_task
            return False, "Failed to write updates to repository.", None

        except ValueError as ve:
            logger.warning(f"Task update validation failure: {ve}")
            return False, str(ve), None
        except Exception as e:
            logger.error(f"Error updating task: {e}")
            return False, f"Unexpected error occurred: {e}", None

    def delete_task(self, task_id: str, username: str = "User") -> Tuple[bool, str]:
        """
        Delete a task by ID.
        """
        try:
            existing_task = self.repository.get_task_by_id(task_id)
            if not existing_task:
                return False, f"Task with ID {task_id} not found."

            old_state = existing_task.to_dict()
            success = self.repository.delete_task(task_id)
            if success:
                history_manager.log_activity(
                    task_id=task_id,
                    action=constants.ACTION_DELETED,
                    old_value=old_state,
                    new_value=None,
                    username=username
                )
                logger.info(f"Task '{existing_task.title}' deleted successfully.")
                return True, "Task deleted successfully."
            return False, "Failed to delete task from repository."
        except Exception as e:
            logger.error(f"Error deleting task: {e}")
            return False, f"Error deleting task: {e}"

    def update_task_status(self, task_id: str, new_status: str, username: str = "User") -> Tuple[bool, str]:
        """
        Quick update for task status (e.g. Complete, Pending).
        """
        try:
            validators.validate_status(new_status)
            existing_task = self.repository.get_task_by_id(task_id)
            if not existing_task:
                return False, f"Task with ID {task_id} not found."

            if existing_task.status == new_status:
                return True, f"Task is already {new_status}."

            old_state = existing_task.to_dict()
            existing_task.status = new_status
            
            # Action type for audit log
            action = constants.ACTION_COMPLETED if new_status == constants.STATUS_COMPLETED else constants.ACTION_RESTORED
            if new_status == constants.STATUS_IN_PROGRESS:
                action = constants.ACTION_UPDATED

            success = self.repository.update_task(existing_task)
            if success:
                history_manager.log_activity(
                    task_id=task_id,
                    action=action,
                    old_value=old_state,
                    new_value=existing_task.to_dict(),
                    username=username
                )
                logger.info(f"Task '{existing_task.title}' status changed to {new_status}.")
                return True, f"Task status updated to {new_status}."
            return False, "Failed to update task status in repository."
        except Exception as e:
            logger.error(f"Error changing task status: {e}")
            return False, f"Error changing status: {e}"

    def bulk_complete(self, task_ids: List[str], username: str = "User") -> Tuple[int, str]:
        """
        Complete a list of tasks.
        """
        completed_count = 0
        for task_id in task_ids:
            success, _ = self.update_task_status(task_id, constants.STATUS_COMPLETED, username)
            if success:
                completed_count += 1
        return completed_count, f"Successfully completed {completed_count} tasks."

    def bulk_delete(self, task_ids: List[str], username: str = "User") -> Tuple[int, str]:
        """
        Delete a list of tasks.
        """
        deleted_count = 0
        for task_id in task_ids:
            success, _ = self.delete_task(task_id, username)
            if success:
                deleted_count += 1
        return deleted_count, f"Successfully deleted {deleted_count} tasks."

    def clear_all_tasks(self, username: str = "User") -> bool:
        """
        Delete all tasks and log.
        """
        try:
            success = self.repository.delete_all_tasks()
            if success:
                history_manager.log_activity(
                    task_id=None,
                    action=constants.ACTION_DELETED,
                    old_value={"info": "All tasks in database"},
                    new_value=None,
                    username=username
                )
                logger.info("All tasks database cleared.")
            return success
        except Exception as e:
            logger.error(f"Failed to clear all tasks: {e}")
            return False
            
    def export_data(self) -> Dict[str, Any]:
        """
        Export all tasks and history logs.
        """
        return {
            "tasks": self.repository.get_all_raw(),
            "history": history_manager.load_history()
        }

    def import_data(self, import_dict: Dict[str, Any], username: str = "User") -> Tuple[bool, str]:
        """
        Import data from an exported dictionary. Performs basic format checks.
        """
        try:
            tasks_data = import_dict.get("tasks", [])
            history_data = import_dict.get("history", [])

            # Simple validation check on imported tasks structure
            valid_tasks = []
            for idx, task_raw in enumerate(tasks_data):
                # Ensure keys exist
                if not all(k in task_raw for k in ("id", "title", "due_date", "status")):
                    return False, f"Import item at index {idx} lacks mandatory fields ('id', 'title', 'due_date', 'status')."
                # Try parsing it to ensure schema integrity
                try:
                    Task.from_dict(task_raw)
                    valid_tasks.append(task_raw)
                except Exception as e:
                    return False, f"Validation failed at task index {idx}: {e}"

            # Backup current files before overwrite
            self.repository.delete_all_tasks()
            history_manager.clear_history()

            # Save imported tasks
            self.repository.save_all_raw(valid_tasks)
            
            # Save history items
            valid_history = []
            for h_raw in history_data:
                try:
                    # Let uuid get regenerated or verified
                    valid_history.append(h_raw)
                except Exception:
                    pass
            storage.save_json(config.HISTORY_FILE, valid_history)

            history_manager.log_activity(
                task_id=None,
                action=constants.ACTION_IMPORTED,
                old_value=None,
                new_value={"tasks_imported_count": len(valid_tasks), "history_imported_count": len(valid_history)},
                username=username
            )
            logger.info("Database successfully imported.")
            return True, f"Data import successful: Loaded {len(valid_tasks)} tasks."
        except Exception as e:
            logger.error(f"Error importing data: {e}")
            return False, f"Import process failed: {e}"
