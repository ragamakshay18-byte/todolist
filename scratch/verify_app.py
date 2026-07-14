"""
Verification Script for Antigravity To-Do List Application.
Runs backend unit tests on services, repositories, validators, and retrieval indexer.
"""
import sys
import os
from datetime import date, timedelta

# Include root folder at the front of sys.path to avoid built-in package collision
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.task_service import TaskService
from repository.task_repository import TaskRepository
from antigravity.retrieval import TaskRetrievalEngine
from models.task_model import Task
import constants

def run_tests():
    print("--------------------------------------------------")
    print("Starting Antigravity Task Verification Tests...")
    print("--------------------------------------------------")

    # 1. Clear database state for clean test run
    repo = TaskRepository()
    service = TaskService(repository=repo)
    
    # Save original tasks to restore later
    original_tasks = repo.get_all_raw()
    repo.delete_all_tasks()
    
    try:
        # Test Case 1: Empty title validation
        print("Test 1: Empty title validation... ", end="")
        success, msg, task = service.create_task(
            title="", 
            due_date=date.today().isoformat()
        )
        assert not success, "Should fail with empty title"
        assert "empty or blank" in msg, f"Incorrect validation msg: {msg}"
        print("Passed")

        # Test Case 2: Past due date validation
        print("Test 2: Past due date validation... ", end="")
        past_date = (date.today() - timedelta(days=2)).isoformat()
        success, msg, task = service.create_task(
            title="Past Due Task", 
            due_date=past_date
        )
        assert not success, "Should fail with past due date"
        assert "cannot be in the past" in msg, f"Incorrect validation msg: {msg}"
        print("Passed")

        # Test Case 3: Successful creation
        print("Test 3: Task creation... ", end="")
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        success, msg, task1 = service.create_task(
            title="Read book",
            description="Read 2 chapters of Python Design Patterns",
            priority=constants.PRIORITY_HIGH,
            category=constants.CATEGORY_PERSONAL,
            due_date=tomorrow,
            tags=["learning", "python"]
        )
        assert success, f"Failed task creation: {msg}"
        assert task1 is not None
        assert task1.title == "Read book"
        print("Passed")

        # Test Case 4: Duplicate detection
        print("Test 4: Duplicate task detection... ", end="")
        success, msg, task2 = service.create_task(
            title="Read book",
            due_date=tomorrow
        )
        assert not success, "Should block duplicate creation"
        assert "already exists" in msg, f"Incorrect validation msg: {msg}"
        print("Passed")

        # Test Case 5: Service Status updates
        print("Test 5: Task status toggle update... ", end="")
        success, msg = service.update_task_status(task1.id, constants.STATUS_COMPLETED)
        assert success, f"Status toggle failed: {msg}"
        updated_task = repo.get_task_by_id(task1.id)
        assert updated_task.status == constants.STATUS_COMPLETED
        print("Passed")

        # Test Case 6: Retrieval & Search Indexing
        print("Test 6: Retrieval engine & semantic query... ", end="")
        # Create extra tasks for ranking test
        service.create_task("Buy orange milk juice", priority="Low", category="Shopping", due_date=tomorrow, tags=["groceries"])
        service.create_task("Finish project milestones", priority="High", category="Work", due_date=tomorrow)
        
        all_tasks = service.get_all_tasks()
        retrieval = TaskRetrievalEngine(all_tasks)
        
        # Search by priority filter
        prio_tasks = retrieval.filter_by_fields(priority=constants.PRIORITY_HIGH)
        assert len(prio_tasks) >= 2, f"Failed to retrieve high priority items, got: {len(prio_tasks)}"
        
        # Keyword search
        kw_results = retrieval.search_keyword("orange")
        assert len(kw_results) == 1, "Should find orange in title"
        assert kw_results[0].title == "Buy orange milk juice"
        
        # Semantic similarity matching (TF-IDF ranking)
        semantic_ranked = retrieval.search_semantic("python programming book")
        assert len(semantic_ranked) > 0
        # The book task should have higher rank than milestones
        highest_match, score = semantic_ranked[0]
        assert "book" in highest_match.title.lower(), f"Top match should be book task, got: {highest_match.title}"
        print("Passed")

    except AssertionError as e:
        print(f"Failed: {e}")
    except Exception as e:
        print(f"Error during tests: {e}")
    finally:
        # Restore original database
        repo.save_all_raw(original_tasks)
        print("--------------------------------------------------")
        print("Verification script run complete. Tasks database restored.")
        print("--------------------------------------------------")

if __name__ == "__main__":
    run_tests()
