import os
import sqlite3
from pathlib import Path


class DatabaseConnection:
    def __init__(self, database_path=None):
        database_path = database_path or os.getenv("DATABASE_PATH", "data/banking_rag.db")
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self):
        connection = sqlite3.connect(str(self.database_path))
        connection.row_factory = sqlite3.Row
        return connection

    def execute(self, sql, parameters=(), fetchone=False, fetchall=False):
        with self.connect() as connection:
            cursor = connection.execute(sql, parameters)
            if fetchone:
                return cursor.fetchone()
            if fetchall:
                return cursor.fetchall()
            return cursor.lastrowid