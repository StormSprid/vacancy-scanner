import sqlite3
from pathlib import Path

_DB_PATH = Path("vacancy_bot.db")


def init_db() -> None:
    with sqlite3.connect(_DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sent_messages (
                channel    TEXT    NOT NULL,
                message_id INTEGER NOT NULL,
                PRIMARY KEY (channel, message_id)
            )
            """
        )


def is_already_sent(channel: str, message_id: int) -> bool:
    with sqlite3.connect(_DB_PATH) as conn:
        row = conn.execute(
            "SELECT 1 FROM sent_messages WHERE channel = ? AND message_id = ?",
            (channel, message_id),
        ).fetchone()
        return row is not None


def mark_as_sent(channel: str, message_id: int) -> None:
    with sqlite3.connect(_DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO sent_messages (channel, message_id) VALUES (?, ?)",
            (channel, message_id),
        )
