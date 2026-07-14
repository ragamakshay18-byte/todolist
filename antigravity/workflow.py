"""
Workflow orchestrator implementing the Antigravity lifecycle workflow.
Coordinates: User Input -> Validation -> Task Service -> Repository -> Storage -> History Logger -> Retrieval Index -> UI Update
"""
from typing import Dict, Any, Tuple, Optional, List
from antigravity.task_agent import TaskAgent
from antigravity.retrieval import TaskRetrievalEngine
from services.task_service import TaskService
from models.task_model import Task
import constants
from logger import logger

class WorkflowManager:
    """
    Coordinates agent pipeline execution and system actions.
    """
    def __init__(self, task_service: TaskService):
        self.task_service = task_service
        self.agent = TaskAgent()

    def process_command(self, user_input: str, username: str = "User") -> Dict[str, Any]:
        """
        Execute the pipeline workflow for a natural language request.
        
        Lifecycle:
        1. User Input: Accepts user prompt.
        2. Parse & Validate: Passes prompt to TaskAgent.
        3. Task Service: Maps command to appropriate service.
        4. Repository & Storage: Updates JSON storage.
        5. History Logger: Writes to history.json.
        6. Retrieval Index: Queries/filters updated repository.
        7. UI Update: Returns execution summary.
        """
        logger.info(f"Workflow pipeline started for input: '{user_input}' by {username}")
        
        # 1. Parse User Input
        intent = self.agent.parse_intent(user_input)
        action = intent.get("action")
        params = intent.get("params", {})
        
        result = {
            "success": False,
            "action": action,
            "agent_message": intent.get("message", ""),
            "pipeline_message": "",
            "data": None
        }

        # 2. Execute Intent Lifecycle
        try:
            if action == "help":
                result["success"] = True
                result["pipeline_message"] = "Displayed agent help commands."
                
            elif action == "add":
                # Create Task via Service Layer (runs validations, storage write, history write)
                success, msg, task = self.task_service.create_task(
                    title=params.get("title", ""),
                    priority=params.get("priority", "Medium"),
                    category=params.get("category", "Other"),
                    due_date=params.get("due_date", ""),
                    tags=params.get("tags", []),
                    username=username
                )
                result["success"] = success
                result["pipeline_message"] = msg
                result["data"] = task.to_dict() if task else None

            elif action == "complete":
                target = params.get("target", "")
                # Query index to find the task
                tasks = self.task_service.get_all_tasks()
                retrieval = TaskRetrievalEngine(tasks)
                found_tasks = retrieval.search_keyword(target)
                
                # Filter out already completed ones
                pending_matches = [t for t in found_tasks if t.status != constants.STATUS_COMPLETED]
                
                if not pending_matches:
                    result["success"] = False
                    result["pipeline_message"] = f"No pending tasks matching '{target}' were found."
                elif len(pending_matches) > 1:
                    # Ambiguous, return list
                    result["success"] = False
                    result["pipeline_message"] = f"Multiple matching tasks found for '{target}'. Please be more specific:\n" + \
                                                 "\n".join([f"- {t.title} (due {t.due_date})" for t in pending_matches])
                else:
                    task = pending_matches[0]
                    success, msg = self.task_service.update_task_status(task.id, constants.STATUS_COMPLETED, username)
                    result["success"] = success
                    result["pipeline_message"] = msg
                    result["data"] = task.to_dict()

            elif action == "delete":
                target = params.get("target", "")
                tasks = self.task_service.get_all_tasks()
                retrieval = TaskRetrievalEngine(tasks)
                found_tasks = retrieval.search_keyword(target)
                
                if not found_tasks:
                    result["success"] = False
                    result["pipeline_message"] = f"No tasks matching '{target}' were found."
                elif len(found_tasks) > 1:
                    result["success"] = False
                    result["pipeline_message"] = f"Multiple matching tasks found for '{target}'. Please be more specific:\n" + \
                                                 "\n".join([f"- {t.title} (due {t.due_date})" for t in found_tasks])
                else:
                    task = found_tasks[0]
                    success, msg = self.task_service.delete_task(task.id, username)
                    result["success"] = success
                    result["pipeline_message"] = msg
                    result["data"] = task.to_dict()

            elif action == "search":
                query = params.get("query", "")
                tasks = self.task_service.get_all_tasks()
                retrieval = TaskRetrievalEngine(tasks)
                
                # Perform simulated semantic search
                scored_results = retrieval.search_semantic(query)
                # Keep matches that are non-zero similarity
                matches = [t for t, score in scored_results if score > 0]
                
                # If no matches by score, fallback to keyword search
                if not matches:
                    matches = retrieval.search_keyword(query)
                
                result["success"] = True
                result["pipeline_message"] = f"Found {len(matches)} matching tasks."
                result["data"] = [t.to_dict() for t in matches]

            else:
                result["success"] = False
                result["pipeline_message"] = "Unknown command intent."

        except Exception as e:
            logger.error(f"Pipeline failure executing command: {e}")
            result["success"] = False
            result["pipeline_message"] = f"Pipeline execution failed: {e}"

        logger.info(f"Workflow pipeline complete. Success: {result['success']}")
        return result
