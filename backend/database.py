
import sqlite3
from pathlib import Path
from uuid import uuid4
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "chat_history.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
                ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


def create_conversation(title):
    conversation_id = str(uuid4())
    current_time = datetime.now().isoformat()

    connection = get_connection()

    connection.execute("""
        INSERT INTO conversations
        (id, title, created_at, updated_at)
        VALUES (?, ?, ?, ?)
    """, (conversation_id, title, current_time, current_time))

    connection.commit()
    connection.close()

    return conversation_id


def save_message(conversation_id, role, content):
    current_time = datetime.now().isoformat()

    connection = get_connection()

    connection.execute("""
        INSERT INTO messages
        (conversation_id, role, content, created_at)
        VALUES (?, ?, ?, ?)
    """, (conversation_id, role, content, current_time))

    connection.execute("""
        UPDATE conversations
        SET updated_at = ?
        WHERE id = ?
    """, (current_time, conversation_id))

    connection.commit()
    connection.close()


def get_conversations():
    connection = get_connection()

    conversations = connection.execute("""
        SELECT * FROM conversations
        ORDER BY updated_at DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in conversations]


def get_messages(conversation_id):
    connection = get_connection()

    messages = connection.execute("""
        SELECT * FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
    """, (conversation_id,)).fetchall()

    connection.close()

    return [dict(row) for row in messages]


def delete_conversation(conversation_id):
    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM conversations
        WHERE id = ?
    """, (conversation_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted


init_db()
