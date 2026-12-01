import sqlite3
from contextlib import closing
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    priority TEXT NOT NULL DEFAULT 'medium',
    status TEXT NOT NULL DEFAULT 'pending',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

PRIORITIES = {"low", "medium", "high"}
STATUSES = {"pending", "in_progress", "done"}


def connect(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(database_path):
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    with closing(connect(database_path)) as connection:
        connection.executescript(SCHEMA)


def clear_tasks(database_path):
    with closing(connect(database_path)) as connection:
        with connection:
            connection.execute("DELETE FROM tasks")
            connection.execute("DELETE FROM sqlite_sequence WHERE name='tasks'")


def create_task(database_path, title, description="", priority="medium", status="pending"):
    with closing(connect(database_path)) as connection:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO tasks (title, description, priority, status)
                VALUES (?, ?, ?, ?)
                """,
                (title, description, priority, status),
            )
            return cursor.lastrowid


def list_tasks(database_path):
    with closing(connect(database_path)) as connection:
        rows = connection.execute("SELECT * FROM tasks ORDER BY id").fetchall()
        return [dict(row) for row in rows]


def get_task(database_path, task_id):
    with closing(connect(database_path)) as connection:
        row = connection.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return dict(row) if row else None


def update_task(database_path, task_id, title, description="", priority="medium", status="pending"):
    with closing(connect(database_path)) as connection:
        with connection:
            cursor = connection.execute(
                """
                UPDATE tasks
                SET title = ?, description = ?, priority = ?, status = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (title, description, priority, status, task_id),
            )
            return cursor.rowcount > 0


def delete_task(database_path, task_id):
    with closing(connect(database_path)) as connection:
        with connection:
            cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            return cursor.rowcount > 0
