import pytest
import task_manager


@pytest.fixture
def manager():
    # create a new TaskManager for each test
    return task_manager.TaskManager()


##### TASK CREATION TESTS #####
def test_create_task(manager):
    # test creating a task with valid title and description
    task = manager.create_task("Test Task", "This is a test task.")
    assert task.title == "Test Task"
    assert task.description == "This is a test task."
    assert task.status == "todo"


def test_create_task_empty_title(manager):
# test creating a task with an empty title raises ValueError
    with pytest.raises(ValueError, match="Task title cannot be empty."):
        manager.create_task("", "This task has no title.")


##### TASK LISTING TESTS #####
def test_list_tasks(manager):
    # test listing tasks after creating one
    task = manager.create_task("Test Task", "This is a test task.")
    tasks = manager.list_tasks()
    assert len(tasks) == 1
    assert tasks[0].title == "Test Task"


def test_list_tasks_invalid_status(manager):
    # test listing tasks with an invalid status raises ValueError
    with pytest.raises(ValueError, match="Invalid status. Status must be one of"):
        manager.list_tasks(status="invalid_status")


##### TASK UPDATE TESTS #####
def test_update_task(manager):
    # test updating a task's status
    task = manager.create_task("Test Task", "This is a test task.")
    updated_task = manager.update_task(task.id, status="in_progress")
    assert updated_task.status == "in_progress"


def test_update_task_invalid_status(manager):
    # test that updating a task with invalid status raises ValueError
    task = manager.create_task("Test Task", "This is a test task.")
    with pytest.raises(ValueError, match="Invalid status. Status must be one of"):
        manager.update_task(task.id, status="invalid_status")


def test_update_nonexistent_task(manager):
    # test that updating a non-existent task raises ValueError
    with pytest.raises(ValueError, match="Task not found."):
        manager.update_task(999, status="done")


def test_task_id_immutable(manager):
    # test that task ID cannot be changed through update
    task = manager.create_task("Test Task", "Test description")
    original_id = task.id
    
    # Update other fields
    updated_task = manager.update_task(task.id, title="Updated Title", description="Updated description", status="in_progress")
    
    # Verify ID remains unchanged
    assert updated_task.id == original_id
    assert updated_task.title == "Updated Title"
    assert updated_task.description == "Updated description"
    assert updated_task.status == "in_progress"


##### TASK DELETION TESTS #####
def test_delete_task(manager):
    # test deleting a task
    task = manager.create_task("Test Task", "This is a test task.")
    deleted_task = manager.delete_task(task.id)
    assert deleted_task.title == "Test Task"
    assert manager.get_task(task.id) is None


def test_delete_nonexistent_task(manager):
    # test that deleting a non-existent task raises ValueError
    with pytest.raises(ValueError, match="Task not found."):
        manager.delete_task(999)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
