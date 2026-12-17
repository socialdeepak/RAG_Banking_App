import json

from database.db_connection import DatabaseConnection


class CustomerRepository:
    def __init__(self, database_connection=None):
        self.database = database_connection or DatabaseConnection()
        self.database.execute(
            """CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT UNIQUE NOT NULL,
                name TEXT,
                segment TEXT,
                profile_json TEXT
            )"""
        )

    def upsert(self, customer_id, name=None, segment=None, profile_json=None):
        return self.database.execute(
            """INSERT INTO customers (customer_id, name, segment, profile_json)
               VALUES (?, ?, ?, ?)
               ON CONFLICT(customer_id) DO UPDATE SET
               name=excluded.name, segment=excluded.segment, profile_json=excluded.profile_json""",
            (customer_id, name, segment, profile_json),
        )

    def get(self, customer_id):
        row = self.database.execute(
            "SELECT * FROM customers WHERE customer_id = ?",
            (customer_id,),
            fetchone=True,
        )
        return dict(row) if row else None

    def list_synthetic_home_loans(self):
        rows = self.database.execute(
            """SELECT customer_id, name, profile_json
               FROM home_loans
               WHERE is_synthetic = 1
               ORDER BY customer_id""",
            fetchall=True,
        )
        profiles = []
        for row in rows:
            profile = dict(row)
            profile["profile"] = json.loads(profile.pop("profile_json"))
            profiles.append(profile)
        return profiles