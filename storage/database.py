"""
DataStorage  (class diagram)
Attributes: audioStoragePath, textStoragePath
Library: SQLite
Security NFR: local encrypted storage
Safety NFR: auto-save transcripts during recording
Performance NFR: dashboard loads within 5 seconds
"""

import os
import json
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "silentnote.db")


class DataStorage:
    def __init__(self):
        self.audioStoragePath = os.path.join(
            os.path.dirname(__file__), "..", "assets", "audio"
        )
        self.textStoragePath = os.path.join(
            os.path.dirname(__file__), "..", "assets", "transcripts"
        )
        os.makedirs(self.audioStoragePath, exist_ok=True)
        os.makedirs(self.textStoragePath,  exist_ok=True)

        self._conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS meetings (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                title         TEXT    NOT NULL,
                date          TEXT    NOT NULL,
                duration_sec  INTEGER DEFAULT 0,
                language      TEXT    DEFAULT 'en',
                transcript    TEXT,
                summary       TEXT,
                action_items  TEXT,
                key_points    TEXT,
                speaker_data  TEXT,
                emotion_data  TEXT,
                created_at    TEXT    DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS snapshots (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_id INTEGER NOT NULL,
                file_path  TEXT    NOT NULL,
                taken_at   TEXT    DEFAULT (datetime('now')),
                FOREIGN KEY (meeting_id) REFERENCES meetings(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS autosave (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT    NOT NULL DEFAULT 'current',
                chunk_text TEXT    NOT NULL,
                saved_at   TEXT    DEFAULT (datetime('now'))
            );
        """)
        self._conn.commit()

    # ── Meetings ───────────────────────────────────────────────────────────
    def save_meeting(self, minutes) -> int:
        cur = self._conn.execute(
            """INSERT INTO meetings
               (title,date,duration_sec,language,transcript,summary,
                action_items,key_points,speaker_data,emotion_data)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (
                minutes.title, minutes.date, minutes.duration_sec,
                minutes.language, minutes.transcript, minutes.summary,
                json.dumps(minutes.action_items),
                json.dumps(minutes.key_points),
                json.dumps(minutes.speaker_data),
                json.dumps(minutes.emotion_data),
            )
        )
        self._conn.commit()
        return cur.lastrowid

    def get_meeting(self, meeting_id: int):
        row = self._conn.execute(
            "SELECT * FROM meetings WHERE id=?", (meeting_id,)
        ).fetchone()
        return self._to_minutes(row) if row else None

    def get_all_meetings(self, filters: dict = None) -> list:
        q, params = "SELECT id,title,date,duration_sec,language FROM meetings", []
        if filters:
            clauses = []
            if "language" in filters:
                clauses.append("language=?"); params.append(filters["language"])
            if "date_from" in filters:
                clauses.append("date>=?");    params.append(filters["date_from"])
            if clauses:
                q += " WHERE " + " AND ".join(clauses)
        q += " ORDER BY created_at DESC"
        return [dict(r) for r in self._conn.execute(q, params).fetchall()]

    def search_meetings(self, query: str) -> list:
        p = f"%{query}%"
        rows = self._conn.execute(
            """SELECT id,title,date FROM meetings
               WHERE transcript LIKE ? OR summary LIKE ? OR title LIKE ?
               ORDER BY created_at DESC""",
            (p, p, p)
        ).fetchall()
        return [dict(r) for r in rows]

    def delete_meeting(self, meeting_id: int):
        self._conn.execute("DELETE FROM meetings WHERE id=?", (meeting_id,))
        self._conn.commit()

    # ── Snapshots ──────────────────────────────────────────────────────────
    def save_snapshot(self, meeting_id: int, file_path: str):
        self._conn.execute(
            "INSERT INTO snapshots (meeting_id,file_path) VALUES (?,?)",
            (meeting_id, file_path)
        )
        self._conn.commit()

    def get_snapshots(self, meeting_id: int) -> list:
        rows = self._conn.execute(
            "SELECT file_path FROM snapshots WHERE meeting_id=?", (meeting_id,)
        ).fetchall()
        return [r["file_path"] for r in rows]

    # ── Auto-save (Safety NFR) ─────────────────────────────────────────────
    def autosave_transcript(self, text: str, session_id: str = "current"):
        self._conn.execute(
            "INSERT INTO autosave (session_id,chunk_text) VALUES (?,?)",
            (session_id, text)
        )
        self._conn.commit()

    def get_autosaved(self, session_id: str = "current") -> str:
        rows = self._conn.execute(
            "SELECT chunk_text FROM autosave WHERE session_id=? ORDER BY id",
            (session_id,)
        ).fetchall()
        return " ".join(r["chunk_text"] for r in rows)

    def clear_autosave(self, session_id: str = "current"):
        self._conn.execute(
            "DELETE FROM autosave WHERE session_id=?", (session_id,)
        )
        self._conn.commit()

    # ── Helper ─────────────────────────────────────────────────────────────
    def _to_minutes(self, row):
        from ai.minutes_generator import MeetingMinutes
        return MeetingMinutes(
            title        = row["title"],
            date         = row["date"],
            duration_sec = row["duration_sec"],
            language     = row["language"],
            transcript   = row["transcript"]   or "",
            summary      = row["summary"]      or "",
            action_items = json.loads(row["action_items"] or "[]"),
            key_points   = json.loads(row["key_points"]   or "[]"),
            speaker_data = json.loads(row["speaker_data"] or "{}"),
            emotion_data = json.loads(row["emotion_data"] or "{}"),
        )
