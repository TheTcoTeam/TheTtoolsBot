"""Lightweight SQLite persistence for temp-mail accounts, user modes, and stats."""

from contextlib import contextmanager
import secrets
import sqlite3
import time
from typing import Optional
from config import DB_PATH


@contextmanager
def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS mail_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                address TEXT NOT NULL,
                password TEXT NOT NULL,
                token TEXT NOT NULL,
                account_id TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS user_states (
                chat_id INTEGER PRIMARY KEY,
                mode TEXT NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS stats (
                metric TEXT PRIMARY KEY,
                count INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS user_prefs (
                chat_id INTEGER PRIMARY KEY,
                lang TEXT NOT NULL,
                updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS secret_notes (
                token TEXT PRIMARY KEY,
                creator_chat_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                remind_at INTEGER NOT NULL,
                sent INTEGER NOT NULL DEFAULT 0
            );
            """
        )


def increment_stat(metric: str) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO stats (metric, count) VALUES (?, 1)
            ON CONFLICT(metric) DO UPDATE SET count = count + 1
            """,
            (metric,),
        )


def get_stats() -> dict[str, int]:
    with _connect() as conn:
        rows = conn.execute("SELECT metric, count FROM stats ORDER BY count DESC").fetchall()
        total_mails = conn.execute("SELECT COUNT(*) FROM mail_accounts").fetchone()[0]
        active_mails = conn.execute("SELECT COUNT(*) FROM mail_accounts WHERE is_active = 1").fetchone()[0]
    data = {row["metric"]: row["count"] for row in rows}
    data["total_inboxes_created"] = total_mails
    data["active_inboxes"] = active_mails
    return data


def set_user_mode(chat_id: int, mode: str) -> None:
    with _connect() as conn:
        if not mode:
            conn.execute("DELETE FROM user_states WHERE chat_id = ?", (chat_id,))
        else:
            conn.execute(
                """
                INSERT INTO user_states (chat_id, mode, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET mode = excluded.mode, updated_at = excluded.updated_at
                """,
                (chat_id, mode, int(time.time())),
            )


def get_user_mode(chat_id: int) -> str:
    with _connect() as conn:
        row = conn.execute("SELECT mode FROM user_states WHERE chat_id = ?", (chat_id,)).fetchone()
        return row["mode"] if row else ""


def set_user_lang(chat_id: int, lang: str) -> None:
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO user_prefs (chat_id, lang, updated_at) VALUES (?, ?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET lang = excluded.lang, updated_at = excluded.updated_at
            """,
            (chat_id, lang, int(time.time())),
        )


def get_user_lang(chat_id: int) -> Optional[str]:
    with _connect() as conn:
        row = conn.execute("SELECT lang FROM user_prefs WHERE chat_id = ?", (chat_id,)).fetchone()
        return row["lang"] if row else None


def create_secret_note(creator_chat_id: int, content: str) -> str:
    token = secrets.token_urlsafe(12)
    with _connect() as conn:
        conn.execute(
            "INSERT INTO secret_notes (token, creator_chat_id, content, created_at) VALUES (?, ?, ?, ?)",
            (token, creator_chat_id, content, int(time.time())),
        )
    return token


def consume_secret_note(token: str) -> Optional[str]:
    with _connect() as conn:
        row = conn.execute(
            "SELECT content FROM secret_notes WHERE token = ?",
            (token,),
        ).fetchone()
        if not row:
            return None
        conn.execute("DELETE FROM secret_notes WHERE token = ?", (token,))
        return row["content"]


def add_reminder(chat_id: int, text: str, remind_at: int) -> int:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO reminders (chat_id, text, remind_at, sent) VALUES (?, ?, ?, 0)",
            (chat_id, text, remind_at),
        )
        return int(cur.lastrowid)


def get_due_reminders(now_ts: int) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, chat_id, text FROM reminders WHERE sent = 0 AND remind_at <= ?",
            (now_ts,),
        ).fetchall()
        if rows:
            ids = [(r["id"],) for r in rows]
            conn.executemany("UPDATE reminders SET sent = 1 WHERE id = ?", ids)
        return [dict(r) for r in rows]


def list_user_reminders(chat_id: int) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT id, text, remind_at FROM reminders WHERE chat_id = ? AND sent = 0 ORDER BY remind_at ASC LIMIT 10",
            (chat_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def save_mail_account(chat_id: int, address: str, password: str, token: str, account_id: str) -> None:
    with _connect() as conn:
        conn.execute("UPDATE mail_accounts SET is_active = 0 WHERE chat_id = ?", (chat_id,))
        conn.execute(
            """
            INSERT INTO mail_accounts (chat_id, address, password, token, account_id, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?)
            """,
            (chat_id, address, password, token, account_id, int(time.time())),
        )


def get_active_mail(chat_id: int) -> Optional[dict]:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM mail_accounts WHERE chat_id = ? AND is_active = 1 ORDER BY id DESC LIMIT 1",
            (chat_id,),
        ).fetchone()
        return dict(row) if row else None


def list_user_mails(chat_id: int, limit: int = 5) -> list[dict]:
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM mail_accounts WHERE chat_id = ? ORDER BY id DESC LIMIT ?",
            (chat_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def switch_active_mail(chat_id: int, mail_db_id: int) -> Optional[dict]:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM mail_accounts WHERE id = ? AND chat_id = ?",
            (mail_db_id, chat_id),
        ).fetchone()
        if not row:
            return None
        conn.execute("UPDATE mail_accounts SET is_active = 0 WHERE chat_id = ?", (chat_id,))
        conn.execute("UPDATE mail_accounts SET is_active = 1 WHERE id = ?", (mail_db_id,))
        return dict(row)


def burn_active_mail(chat_id: int) -> Optional[dict]:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM mail_accounts WHERE chat_id = ? AND is_active = 1 ORDER BY id DESC LIMIT 1",
            (chat_id,),
        ).fetchone()
        if not row:
            return None
        conn.execute("DELETE FROM mail_accounts WHERE id = ?", (row["id"],))
        return dict(row)
