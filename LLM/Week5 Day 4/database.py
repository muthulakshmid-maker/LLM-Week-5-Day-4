import hashlib
import sqlite3

from config import USER1_API_KEY, USER2_API_KEY

DATABASE_NAME = "api_keys.db"


class DatabaseSession:
    def __init__(self):
        self.connection = sqlite3.connect(
            DATABASE_NAME,
            check_same_thread=False,
        )
        self.connection.row_factory = sqlite3.Row

        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                key_hash TEXT UNIQUE NOT NULL,
                request_count INTEGER DEFAULT 0
            )
        """
        )
        self.connection.commit()
        self.create_default_users()

    @staticmethod
    def hash_api_key(api_key):
        return hashlib.sha256(api_key.encode("utf-8")).hexdigest()

    def create_default_users(self):
        users = [
            ("Arun", USER1_API_KEY),
            ("Priya", USER2_API_KEY),
        ]

        for username, api_key in users:
            if api_key:
                key_hash = self.hash_api_key(api_key)
                self.connection.execute(
                    """INSERT OR IGNORE INTO api_keys
                    (username, key_hash) VALUES (?, ?)""",
                    (username, key_hash),
                )

        self.connection.commit()

    def get_user_by_key(self, api_key):
        key_hash = self.hash_api_key(api_key)
        return self.connection.execute(
            "SELECT * FROM api_keys WHERE key_hash = ?",
            (key_hash,),
        ).fetchone()

    def increment_request_count(self, key_hash):
        self.connection.execute(
            """UPDATE api_keys
            SET request_count = request_count + 1
            WHERE key_hash = ?""",
            (key_hash,),
        )
        self.connection.commit()

    def close(self):
        self.connection.close()


def get_db():
    db = DatabaseSession()
    try:
        yield db
    finally:
        db.close()
