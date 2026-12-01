"""SQLite storage: schema + query helpers."""
import sqlite3, json, os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password_hash TEXT,
  email TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS profiles (
  id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER UNIQUE, name TEXT, college TEXT,
  attendance REAL, min_attendance REAL, budget REAL, food TEXT,
  accommodation TEXT, interests TEXT, starting_city TEXT,
  available_dates TEXT, accessibility TEXT, emergency_contact TEXT);
CREATE TABLE IF NOT EXISTS groups (
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, created_by INTEGER, created_at TEXT);
CREATE TABLE IF NOT EXISTS group_members (
  group_id INTEGER, user_id INTEGER, role TEXT DEFAULT 'member',
  PRIMARY KEY (group_id, user_id));
CREATE TABLE IF NOT EXISTS expenses (
  id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER, description TEXT, amount REAL,
  paid_by INTEGER, split_type TEXT, split_data TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT, expense_id INTEGER, user_id INTEGER, amount REAL);
CREATE TABLE IF NOT EXISTS votes (
  id INTEGER PRIMARY KEY AUTOINCREMENT, group_id INTEGER, user_id INTEGER,
  destination TEXT, created_at TEXT);
CREATE TABLE IF NOT EXISTS visited_destinations (
  scope_key TEXT, destination TEXT, created_at TEXT,
  PRIMARY KEY (scope_key, destination));
"""

def get_conn():
    """Open a connection and make sure all tables exist."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows act like dicts
    conn.executescript(SCHEMA)
    return conn

def now():
    return datetime.now().isoformat(timespec="seconds")

# ---------- users & profiles ----------
def signup(username: str, password_hash: str, email: str):
    """Register a new user. Returns user_id or None if username exists."""
    try:
        with get_conn() as c:
            cur = c.execute(
                "INSERT INTO users (username, password_hash, email, created_at) VALUES (?,?,?,?)",
                (username.strip(), password_hash, email.strip(), now()),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return None

def login(username: str, password_hash: str):
    """Authenticate a user."""
    with get_conn() as c:
        row = c.execute(
            "SELECT * FROM users WHERE username=? AND password_hash=?",
            (username.strip(), password_hash),
        ).fetchone()
        return dict(row) if row else None

def save_profile(user_id: int, p: dict):
    """Insert or update the profile for a user (upsert)."""
    cols = [
        "name", "college", "attendance", "min_attendance", "budget", "food",
        "accommodation", "interests", "starting_city", "available_dates",
        "accessibility", "emergency_contact"
    ]
    vals = [p.get(k, "") for k in cols]
    with get_conn() as c:
        placeholders = ",".join("?" * (len(cols) + 1))
        col_names = "user_id," + ",".join(cols)
        update_clause = ",".join(f"{k}=excluded.{k}" for k in cols)
        c.execute(
            f"INSERT INTO profiles ({col_names}) VALUES ({placeholders}) "
            f"ON CONFLICT(user_id) DO UPDATE SET {update_clause}",
            [user_id, *vals],
        )

def get_profile(user_id: int):
    """Fetch user profile."""
    with get_conn() as c:
        row = c.execute("SELECT * FROM profiles WHERE user_id=?", (user_id,)).fetchone()
        return dict(row) if row else None

# ---------- groups ----------
def create_group(name: str, user_id: int):
    """Create group and assign creator as admin."""
    with get_conn() as c:
        cur = c.execute(
            "INSERT INTO groups (name, created_by, created_at) VALUES (?,?,?)",
            (name.strip() or "Trip Crew", user_id, now()),
        )
        gid = cur.lastrowid
        c.execute(
            "INSERT INTO group_members (group_id, user_id, role) VALUES (?,?,?)",
            (gid, user_id, "admin"),
        )
        return gid

def add_member(group_id: int, user_id: int):
    with get_conn() as c:
        c.execute(
            "INSERT OR IGNORE INTO group_members (group_id, user_id) VALUES (?,?)",
            (group_id, user_id),
        )

def find_user_by_username(username: str):
    with get_conn() as c:
        row = c.execute("SELECT id, username, email FROM users WHERE username=?", (username.strip(),)).fetchone()
        return dict(row) if row else None

def group_members(group_id: int):
    """Return list of (user_id, username, profile_dict) for a group."""
    with get_conn() as c:
        rows = c.execute("""
            SELECT u.id AS uid, u.username, p.*
            FROM group_members gm
            JOIN users u ON u.id = gm.user_id
            LEFT JOIN profiles p ON p.user_id = u.id
            WHERE gm.group_id=?
            ORDER BY u.id ASC
        """, (group_id,)).fetchall()
        result = []
        for r in rows:
            p_dict = {k: r[k] for k in r.keys() if k not in ("uid", "username", "id", "user_id")}
            result.append((r["uid"], r["username"], p_dict))
        return result

def my_groups(user_id: int):
    with get_conn() as c:
        rows = c.execute(
            """SELECT g.* FROM groups g
               JOIN group_members gm ON gm.group_id=g.id
               WHERE gm.user_id=?
               ORDER BY g.id DESC""",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]

# ---------- expenses, payments, votes ----------
def add_expense(group_id: int, description: str, amount: float, paid_by: int, split_type: str, split_data: dict):
    with get_conn() as c:
        cur = c.execute(
            "INSERT INTO expenses (group_id, description, amount, paid_by, split_type, split_data, created_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (group_id, description.strip() or "Expense", float(amount), paid_by, split_type, json.dumps(split_data), now()),
        )
        return cur.lastrowid

def add_payment(expense_id: int, user_id: int, amount: float):
    with get_conn() as c:
        cur = c.execute(
            "INSERT INTO payments (expense_id, user_id, amount) VALUES (?,?,?)",
            (expense_id, user_id, float(amount)),
        )
        return cur.lastrowid

def expenses_of(group_id: int):
    with get_conn() as c:
        exp = c.execute("SELECT * FROM expenses WHERE group_id=? ORDER BY id DESC", (group_id,)).fetchall()
        pay = c.execute(
            "SELECT * FROM payments WHERE expense_id IN (SELECT id FROM expenses WHERE group_id=?)",
            (group_id,),
        ).fetchall()
    return [dict(e) for e in exp], [dict(p) for p in pay]

def cast_vote(group_id: int, user_id: int, destination: str):
    """One vote per member per group: replace the old one."""
    with get_conn() as c:
        c.execute("DELETE FROM votes WHERE group_id=? AND user_id=?", (group_id, user_id))
        c.execute(
            "INSERT INTO votes (group_id, user_id, destination, created_at) VALUES (?,?,?,?)",
            (group_id, user_id, destination.strip(), now()),
        )

def votes_of(group_id: int):
    with get_conn() as c:
        rows = c.execute(
            "SELECT destination, COUNT(*) AS n FROM votes WHERE group_id=? GROUP BY destination ORDER BY n DESC",
            (group_id,),
        ).fetchall()
        return [dict(r) for r in rows]

# ---------- visited / excluded destinations ----------
def mark_visited(scope_key: str, destination: str):
    with get_conn() as c:
        c.execute(
            "INSERT OR IGNORE INTO visited_destinations (scope_key, destination, created_at) VALUES (?,?,?)",
            (scope_key, destination.strip(), now()),
        )

def unmark_visited(scope_key: str, destination: str):
    with get_conn() as c:
        c.execute(
            "DELETE FROM visited_destinations WHERE scope_key=? AND destination=?",
            (scope_key, destination.strip()),
        )

def visited_list(scope_key: str) -> list:
    with get_conn() as c:
        rows = c.execute(
            "SELECT destination FROM visited_destinations WHERE scope_key=? ORDER BY created_at DESC",
            (scope_key,),
        ).fetchall()
        return [r["destination"] for r in rows]
