from datetime import UTC, datetime
from uuid import uuid4


class InMemoryDatabase:
    def __init__(self):
        self.sessions: dict[str, list[dict]] = {}

    def create_session(self) -> str:
        session_id = str(uuid4())
        self.sessions[session_id] = []
        return session_id

    def session_exists(self, session_id: str) -> bool:
        return session_id in self.sessions

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
    ) -> dict:
        message = {
            "role": role,
            "content": content,
            "created_at": datetime.now(UTC),
        }

        self.sessions[session_id].append(message)
        return message

    def get_messages(self, session_id: str) -> list[dict]:
        return self.sessions.get(session_id, [])


database = InMemoryDatabase()
