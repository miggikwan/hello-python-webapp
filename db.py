import os
import sqlite3
from datetime import datetime, timezone

DATABASE_PATH = os.environ.get(
    "DATABASE_PATH",
    os.path.join(os.path.dirname(__file__), "hello_app.db"),
)
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()


def _using_postgres() -> bool:
    return bool(DATABASE_URL)


def _pg_connect():
    import psycopg2

    url = DATABASE_URL
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return psycopg2.connect(url)


def init_db():
    if _using_postgres():
        conn = _pg_connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS greetings (
                        id SERIAL PRIMARY KEY,
                        name TEXT NOT NULL,
                        message TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
            conn.commit()
        finally:
            conn.close()
        return

    conn = sqlite3.connect(DATABASE_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS greetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_greeting(name: str, message: str) -> None:
    created_at = datetime.now(timezone.utc).isoformat()

    if _using_postgres():
        conn = _pg_connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO greetings (name, message, created_at)
                    VALUES (%s, %s, %s)
                    """,
                    (name, message, created_at),
                )
            conn.commit()
        finally:
            conn.close()
        return

    conn = sqlite3.connect(DATABASE_PATH)
    try:
        conn.execute(
            "INSERT INTO greetings (name, message, created_at) VALUES (?, ?, ?)",
            (name, message, created_at),
        )
        conn.commit()
    finally:
        conn.close()


def recent_greetings(limit: int = 10):
    if _using_postgres():
        conn = _pg_connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, name, message, created_at
                    FROM greetings
                    ORDER BY id DESC
                    LIMIT %s
                    """,
                    (limit,),
                )
                rows = cur.fetchall()
        finally:
            conn.close()
        return [
            {"id": r[0], "name": r[1], "message": r[2], "created_at": r[3]}
            for r in rows
        ]

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT id, name, message, created_at
            FROM greetings
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    finally:
        conn.close()

    return [
        {
            "id": row["id"],
            "name": row["name"],
            "message": row["message"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def delete_greeting(greeting_id: int) -> None:
    if _using_postgres():
        conn = _pg_connect()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM greetings WHERE id = %s", (greeting_id,))
            conn.commit()
        finally:
            conn.close()
        return

    conn = sqlite3.connect(DATABASE_PATH)
    try:
        conn.execute("DELETE FROM greetings WHERE id = ?", (greeting_id,))
        conn.commit()
    finally:
        conn.close()


def clear_greetings() -> None:
    if _using_postgres():
        conn = _pg_connect()
        try:
            with conn.cursor() as cur:
                cur.execute("TRUNCATE TABLE greetings RESTART IDENTITY")
            conn.commit()
        finally:
            conn.close()
        return

    conn = sqlite3.connect(DATABASE_PATH)
    try:
        conn.execute("DELETE FROM greetings")
        conn.commit()
    finally:
        conn.close()
