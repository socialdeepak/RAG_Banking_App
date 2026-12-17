from database.db_connection import DatabaseConnection


class ChatHistory:
    def __init__(self, database_connection=None):
        self.database = database_connection or DatabaseConnection()
        self.database.execute(
            """CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )

    def add(self, session_id, role, content):
        return self.database.execute(
            "INSERT INTO chat_history (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, role, content),
        )

    def get_messages(self, session_id, limit=50):
        rows = self.database.execute(
            """SELECT role, content, created_at FROM chat_history
               WHERE session_id = ? ORDER BY id DESC LIMIT ?""",
            (session_id, limit),
            fetchall=True,
        )
        return [dict(row) for row in reversed(rows)]