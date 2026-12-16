"""Ticket storage in SQLite."""
import sqlite3
from contextlib import closing

DB_PATH = "tickets.db"
STATUSES = ["open", "in_progress", "resolved"]


def _run(sql, params=()):
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.row_factory = sqlite3.Row
        db.execute(
            "CREATE TABLE IF NOT EXISTS tickets ("
            "id INTEGER PRIMARY KEY, user TEXT, question TEXT, "
            "status TEXT DEFAULT 'open', reply TEXT DEFAULT '', "
            "created TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        cursor = db.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()], cursor.lastrowid


def create_ticket(user, question):
    return _run("INSERT INTO tickets (user, question) VALUES (?, ?)", (user, question))[1]


def list_tickets(user=None):
    if user is None:
        return _run("SELECT * FROM tickets ORDER BY id DESC")[0]
    return _run("SELECT * FROM tickets WHERE user = ? ORDER BY id DESC", (user,))[0]


def update_ticket(ticket_id, status, reply):
    if status not in STATUSES:
        raise ValueError(f"Unknown status: {status}")
    _run("UPDATE tickets SET status = ?, reply = ? WHERE id = ?", (status, reply.strip(), ticket_id))
