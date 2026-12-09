"""
database.py – SQLite persistence layer for Interview Trainer AI.

Uses a single SQLite file. All writes go through parameterised queries
to prevent SQL injection. Schema is auto-migrated on first run.
"""

import sqlite3
import hashlib
import secrets
import logging
from contextlib import contextmanager
from datetime import datetime
from typing import Optional, List, Dict, Any

from config import config

logger = logging.getLogger(__name__)

DB_PATH = config.app.db_path

# ---------------------------------------------------------------------------
# Schema DDL
# ---------------------------------------------------------------------------

SCHEMA_SQL = """
-- Users table
CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    email           TEXT    NOT NULL UNIQUE,
    password_hash   TEXT    NOT NULL,
    full_name       TEXT    NOT NULL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    last_login      TEXT
);

-- Interview sessions
CREATE TABLE IF NOT EXISTS interview_sessions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    role            TEXT    NOT NULL,
    difficulty      TEXT    NOT NULL,
    questions_json  TEXT,           -- JSON blob of questions
    answers_json    TEXT,           -- JSON blob of user answers
    evaluation_json TEXT,           -- JSON blob of AI evaluation
    overall_score   REAL,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Resume analyses
CREATE TABLE IF NOT EXISTS resume_analyses (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    filename        TEXT,
    ats_score       REAL,
    analysis_json   TEXT,           -- JSON blob of full analysis
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Career roadmaps
CREATE TABLE IF NOT EXISTS career_roadmaps (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    career_goal     TEXT    NOT NULL,
    current_skills  TEXT,
    roadmap_json    TEXT,           -- JSON blob of generated roadmap
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Aptitude test results
CREATE TABLE IF NOT EXISTS aptitude_results (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    module          TEXT    NOT NULL,   -- quantitative / logical / verbal
    score           REAL,
    total_questions INTEGER,
    correct         INTEGER,
    result_json     TEXT,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Saved resumes (builder output)
CREATE TABLE IF NOT EXISTS saved_resumes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    resume_name     TEXT    NOT NULL,
    resume_json     TEXT    NOT NULL,   -- structured resume data
    template        TEXT,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    updated_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Activity log
CREATE TABLE IF NOT EXISTS activity_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    activity_type   TEXT    NOT NULL,
    description     TEXT,
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
"""


# ---------------------------------------------------------------------------
# Connection context manager
# ---------------------------------------------------------------------------

@contextmanager
def get_connection():
    """Yield a SQLite connection with WAL mode and row_factory."""
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Create tables if they do not exist."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_SQL)
    logger.info("Database initialised at %s", DB_PATH)


# ---------------------------------------------------------------------------
# Password utilities
# ---------------------------------------------------------------------------

def _hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    if salt is None:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.sha256(f"{salt}{password}".encode()).hexdigest()
    return pw_hash, salt


def _verify_password(password: str, stored_hash: str) -> bool:
    # stored_hash format: "<salt>:<hash>"
    try:
        salt, pw_hash = stored_hash.split(":", 1)
        computed, _ = _hash_password(password, salt)
        return computed == pw_hash
    except ValueError:
        return False


def _create_hash(password: str) -> str:
    """Return salt:hash string."""
    pw_hash, salt = _hash_password(password)
    return f"{salt}:{pw_hash}"


# ---------------------------------------------------------------------------
# User operations
# ---------------------------------------------------------------------------

def create_user(email: str, password: str, full_name: str) -> Optional[int]:
    """Create a new user. Returns user id or None if email already exists."""
    pw_hash = _create_hash(password)
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO users (email, password_hash, full_name) VALUES (?, ?, ?)",
                (email.lower().strip(), pw_hash, full_name.strip()),
            )
            return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None  # Email already registered


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    """Return user dict if credentials valid, else None."""
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, email, password_hash, full_name FROM users WHERE email = ?",
            (email.lower().strip(),),
        ).fetchone()
        if row and _verify_password(password, row["password_hash"]):
            conn.execute(
                "UPDATE users SET last_login = datetime('now') WHERE id = ?",
                (row["id"],),
            )
            return {"id": row["id"], "email": row["email"], "full_name": row["full_name"]}
    return None


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, email, full_name, created_at, last_login FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return dict(row) if row else None


# ---------------------------------------------------------------------------
# Interview session operations
# ---------------------------------------------------------------------------

def save_interview_session(
    user_id: int,
    role: str,
    difficulty: str,
    questions_json: str,
    answers_json: str,
    evaluation_json: str,
    overall_score: float,
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO interview_sessions
               (user_id, role, difficulty, questions_json, answers_json,
                evaluation_json, overall_score)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user_id, role, difficulty, questions_json,
             answers_json, evaluation_json, overall_score),
        )
        log_activity(user_id, "interview_session",
                     f"Completed interview: {role} ({difficulty}) – score {overall_score:.1f}%",
                     conn=conn)
        return cursor.lastrowid


def get_interview_sessions(user_id: int, limit: int = 50) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT id, role, difficulty, overall_score, created_at
               FROM interview_sessions WHERE user_id = ?
               ORDER BY created_at DESC LIMIT ?""",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


def get_interview_session_detail(session_id: int, user_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM interview_sessions WHERE id = ? AND user_id = ?",
            (session_id, user_id),
        ).fetchone()
        return dict(row) if row else None


# ---------------------------------------------------------------------------
# Resume analysis operations
# ---------------------------------------------------------------------------

def save_resume_analysis(
    user_id: int, filename: str, ats_score: float, analysis_json: str
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO resume_analyses (user_id, filename, ats_score, analysis_json) VALUES (?, ?, ?, ?)",
            (user_id, filename, ats_score, analysis_json),
        )
        log_activity(user_id, "resume_analysis",
                     f"Analysed resume: {filename} – ATS {ats_score:.0f}%", conn=conn)
        return cursor.lastrowid


def get_resume_analyses(user_id: int, limit: int = 20) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, filename, ats_score, created_at FROM resume_analyses WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Career roadmap operations
# ---------------------------------------------------------------------------

def save_career_roadmap(
    user_id: int, career_goal: str, current_skills: str, roadmap_json: str
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO career_roadmaps (user_id, career_goal, current_skills, roadmap_json) VALUES (?, ?, ?, ?)",
            (user_id, career_goal, current_skills, roadmap_json),
        )
        log_activity(user_id, "career_roadmap", f"Generated roadmap for: {career_goal}", conn=conn)
        return cursor.lastrowid


def get_career_roadmaps(user_id: int, limit: int = 10) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, career_goal, created_at FROM career_roadmaps WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Aptitude result operations
# ---------------------------------------------------------------------------

def save_aptitude_result(
    user_id: int,
    module: str,
    score: float,
    total_questions: int,
    correct: int,
    result_json: str,
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO aptitude_results
               (user_id, module, score, total_questions, correct, result_json)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (user_id, module, score, total_questions, correct, result_json),
        )
        log_activity(user_id, "aptitude_test",
                     f"Completed {module} test – {score:.0f}%", conn=conn)
        return cursor.lastrowid


def get_aptitude_results(user_id: int, limit: int = 50) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, module, score, correct, total_questions, created_at FROM aptitude_results WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Saved resume (builder) operations
# ---------------------------------------------------------------------------

def save_resume(
    user_id: int, resume_name: str, resume_json: str, template: str
) -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO saved_resumes (user_id, resume_name, resume_json, template) VALUES (?, ?, ?, ?)",
            (user_id, resume_name, resume_json, template),
        )
        log_activity(user_id, "resume_saved", f"Saved resume: {resume_name}", conn=conn)
        return cursor.lastrowid


def update_resume(resume_id: int, user_id: int, resume_json: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE saved_resumes SET resume_json = ?, updated_at = datetime('now') WHERE id = ? AND user_id = ?",
            (resume_json, resume_id, user_id),
        )


def get_saved_resumes(user_id: int) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, resume_name, template, created_at, updated_at FROM saved_resumes WHERE user_id = ? ORDER BY updated_at DESC",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def get_resume_by_id(resume_id: int, user_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM saved_resumes WHERE id = ? AND user_id = ?",
            (resume_id, user_id),
        ).fetchone()
        return dict(row) if row else None


# ---------------------------------------------------------------------------
# Activity log
# ---------------------------------------------------------------------------

def log_activity(
    user_id: int,
    activity_type: str,
    description: str,
    conn: Optional[sqlite3.Connection] = None,
) -> None:
    """Log an activity. If conn is provided, reuses that transaction."""
    if conn:
        conn.execute(
            "INSERT INTO activity_log (user_id, activity_type, description) VALUES (?, ?, ?)",
            (user_id, activity_type, description),
        )
    else:
        with get_connection() as c:
            c.execute(
                "INSERT INTO activity_log (user_id, activity_type, description) VALUES (?, ?, ?)",
                (user_id, activity_type, description),
            )


def get_recent_activity(user_id: int, limit: int = 10) -> List[Dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT activity_type, description, created_at FROM activity_log WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
        return [dict(r) for r in rows]


# ---------------------------------------------------------------------------
# Dashboard stats
# ---------------------------------------------------------------------------

def get_dashboard_stats(user_id: int) -> Dict[str, Any]:
    with get_connection() as conn:
        interview_count = conn.execute(
            "SELECT COUNT(*) as cnt, AVG(overall_score) as avg_score FROM interview_sessions WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        aptitude_count = conn.execute(
            "SELECT COUNT(*) as cnt, AVG(score) as avg_score FROM aptitude_results WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        resume_count = conn.execute(
            "SELECT COUNT(*) as cnt FROM resume_analyses WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        roadmap_count = conn.execute(
            "SELECT COUNT(*) as cnt FROM career_roadmaps WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        # Score trend – last 10 interview sessions
        trend_rows = conn.execute(
            "SELECT overall_score, created_at FROM interview_sessions WHERE user_id = ? ORDER BY created_at DESC LIMIT 10",
            (user_id,),
        ).fetchall()

    return {
        "interview_count": interview_count["cnt"] or 0,
        "interview_avg_score": round(interview_count["avg_score"] or 0, 1),
        "aptitude_count": aptitude_count["cnt"] or 0,
        "aptitude_avg_score": round(aptitude_count["avg_score"] or 0, 1),
        "resume_analyses": resume_count["cnt"] or 0,
        "roadmaps_created": roadmap_count["cnt"] or 0,
        "score_trend": [{"score": r["overall_score"], "date": r["created_at"]} for r in trend_rows],
    }
