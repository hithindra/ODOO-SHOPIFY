import json
import sqlite3
from typing import Any


class WebhookStore:
    def __init__(self, db_path: str = "webhooks.db") -> None:
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as c:
            c.execute("""
                CREATE TABLE IF NOT EXISTS webhooks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT,
                    event_id TEXT,
                    payload TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            c.commit()

    def save_webhook(
        self,
        event_type: str,
        event_id: str,
        payload: dict[str, Any],
    ) -> None:
        with sqlite3.connect(self.db_path) as c:
            c.execute(
                "INSERT INTO webhooks (event_type, event_id, payload) VALUES (?, ?, ?)",
                (event_type, event_id, json.dumps(payload)),
            )
            c.commit()

    def list_webhooks(self, limit: int = 100) -> list[dict[str, Any]]:
        with sqlite3.connect(self.db_path) as c:
            cur = c.execute(
                "SELECT id, event_type, event_id, payload, created_at FROM webhooks "
                "ORDER BY id DESC LIMIT ?",
                (limit,),
            )
            rows = cur.fetchall()
            return [
                {
                    "id": r[0],
                    "event_type": r[1],
                    "event_id": r[2],
                    "payload": json.loads(r[3]),
                    "created_at": r[4],
                }
                for r in rows
            ]
