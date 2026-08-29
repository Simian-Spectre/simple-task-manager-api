import datetime
import sqlite3
from typing import Optional, List


class Task:
    def __init__(self, id, title, description=None, status="todo", created_at=None):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.created_at = created_at or datetime.datetime.now()

    def __repr__(self):
        return f"Task(id={self.id}, title='{self.title}', status='{self.status}')"


class TaskManager:
    """
    A simple task manager API with SQLite backend
    """

    VALID_STATUSES = ["todo", "in_progress", "done"]

    DB_PATH = ":memory:"  # Default to in-memory database for testing

    def __init__(self, db_path: str = DB_PATH):
        # initialize the db
        self.db_path = db_path
        self.connection = sqlite3.connect(db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self._init_db()
    
    def _init_db(self):
        # initialize the schema
        cursor = self.connection.cursor()
        cursor.execute(SQL_SCHEMA)
        self.connection.commit()
    
    def _validate_title(self, title: str) -> None:
        # reject empty or whitespace-only titles
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty.")
    
    def _validate_status(self, status: str) -> None:
        # reject invalid statuses
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status. Status must be one of {self.VALID_STATUSES}.")
    
    def create_task(self, title: str, description: str = None) -> Task:
        """
        creates a new task

        tasks are created with a default:
            status of "todo"
            timestamp of the current time
        
        Args:
            title (required, cannot be empty)
            description (optional)
        """
        self._validate_title(title)
        
        cursor = self.connection.cursor()
        created_at = datetime.datetime.now().isoformat()
        
        cursor.execute(
            'INSERT INTO tasks (title, description, status, created_at) VALUES (?, ?, ?, ?)',
            (title, description, "todo", created_at)
        )
        self.connection.commit()
        
        task_id = cursor.lastrowid
        return Task(id=task_id, title=title, description=description, status="todo", created_at=created_at)
    
    def list_tasks(self, status: str = None) -> List[Task]:
        """
        lists all tasks
        optionally filtered by status
        
        Args:
            status: filtered by status ('todo', 'in_progress', 'done') 
                    if None, returns all tasks
            
        Returns:
            List of Task objects
        """
        # validate status if provided
        if status is not None:
            self._validate_status(status)

        # fetch Tasks from the database
        cursor = self.connection.cursor()
        
        if status:
            cursor.execute('SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC', (status,))
        else:
            cursor.execute('SELECT * FROM tasks ORDER BY created_at DESC')

        # convert rows to Task objects
        rows = cursor.fetchall()
        tasks = [
            Task(
                id=row['id'],
                title=row['title'],
                description=row['description'],
                status=row['status'],
                created_at=row['created_at']
            )
            for row in rows
        ]

        # bang, light work
        return tasks
    
    def get_task(self, task_id: int) -> Optional[Task]:
        """
        gets a Task by ID
        
        Args:
            task_id: Task ID
            
        Returns:
            Task object or None if not found
        """
        # fetch Task from the database
        cursor = self.connection.cursor()
        cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
        row = cursor.fetchone()

        # convert row to Task and return if found
        if row:
            return Task(
                id=row['id'],
                title=row['title'],
                description=row['description'],
                status=row['status'],
                created_at=row['created_at']
            )

        # return None if not found
        # TODO: consider raising an exception instead
        return None
    
    def update_task(self, task_id: int, title: str = None, description: str = None, status: str = None) -> Task:
        """
        updates a Task
        
        the ID is immutable and cannot be changed
        the created_at timestamp is also preserved and not updated
        
        Args:
            task_id: Task ID (immutable)
            title: updated title (optional)
            description: updated description (optional)
            status: updated status (must be 'todo', 'in_progress', or 'done') (optional)
            
        Returns:
            updated Task object
        """
        task = self.get_task(task_id)
        if not task:
            raise ValueError("Task not found.")
        
        # validate new status if provided
        if status is not None:
            self._validate_status(status)
        
        # validate new title if provided
        if title is not None:
            self._validate_title(title)
        
        # update provided fields
        cursor = self.connection.cursor()
        updates = []
        params = []
        
        if title is not None:
            updates.append('title = ?')
            params.append(title)
        if description is not None:
            updates.append('description = ?')
            params.append(description)
        if status is not None:
            updates.append('status = ?')
            params.append(status)

        # update table only if there are updates
        if updates:
            params.append(task_id)
            query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            self.connection.commit()
        
        # return the UPDATED Task object
        return self.get_task(task_id)
    
    def delete_task(self, task_id: int) -> Task:
        """
        deletes a task
        
        Args:
            task_id: Task ID
            
        Returns:
            Deleted Task object
        """
        task = self.get_task(task_id)

        # if the Task does not exist, raise an error
        if not task:
            raise ValueError("Task not found.")

        # delete the Task from the database
        cursor = self.connection.cursor()
        cursor.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        self.connection.commit()

        # poof, RIP Task, u will be forgotten
        return task
    
    def close(self):
        # close the database connection
        if self.connection:
            self.connection.close()
    
    def __del__(self):
        # close the database connection when the TaskManager is deleted
        # so nice and neat :)
        self.close()

# SQL schema for the tasks table
# TODO: consider moving this to a separate file for better maintainability
# TODO: consider adding more fields (priority, deadline, owner)
SQL_SCHEMA = '''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL DEFAULT 'todo',
                created_at TEXT NOT NULL
            )
        '''
    