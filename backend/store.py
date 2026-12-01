"""SQLite store for prediction history (no external database server)."""
from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_LOCK = threading.Lock()


def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(path: Path) -> None:
    with _LOCK:
        conn = _connect(path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    kind TEXT NOT NULL,
                    source TEXT,
                    input_preview TEXT,
                    label TEXT,
                    confidence REAL,
                    details TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()


def add_prediction(
    path: Path,
    *,
    kind: str,
    source: str,
    input_preview: str,
    label: str,
    confidence: float,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    payload = json.dumps(details or {}, ensure_ascii=False)
    with _LOCK:
        conn = _connect(path)
        try:
            cur = conn.execute(
                """
                INSERT INTO predictions
                    (kind, source, input_preview, label, confidence, details, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (kind, source, input_preview, label, confidence, payload, now),
            )
            conn.commit()
            row_id = cur.lastrowid
        finally:
            conn.close()
    return get_prediction(path, row_id)


def get_prediction(path: Path, pred_id: int) -> dict[str, Any] | None:
    with _LOCK:
        conn = _connect(path)
        try:
            row = conn.execute("SELECT * FROM predictions WHERE id = ?", (pred_id,)).fetchone()
        finally:
            conn.close()
    return _row_to_dict(row) if row else None


def list_predictions(path: Path, kind: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit), 500))
    with _LOCK:
        conn = _connect(path)
        try:
            if kind:
                rows = conn.execute(
                    "SELECT * FROM predictions WHERE kind = ? ORDER BY id DESC LIMIT ?",
                    (kind, limit),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM predictions ORDER BY id DESC LIMIT ?",
                    (limit,),
                ).fetchall()
        finally:
            conn.close()
    return [_row_to_dict(r) for r in rows]


def delete_prediction(path: Path, pred_id: int) -> bool:
    with _LOCK:
        conn = _connect(path)
        try:
            cur = conn.execute("DELETE FROM predictions WHERE id = ?", (pred_id,))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()


def delete_all(path: Path) -> int:
    with _LOCK:
        conn = _connect(path)
        try:
            cur = conn.execute("DELETE FROM predictions")
            conn.commit()
            return cur.rowcount
        finally:
            conn.close()


def stats(path: Path) -> dict[str, Any]:
    with _LOCK:
        conn = _connect(path)
        try:
            total = conn.execute("SELECT COUNT(*) AS n FROM predictions").fetchone()["n"]
            by_kind = {
                row["kind"]: row["n"]
                for row in conn.execute(
                    "SELECT kind, COUNT(*) AS n FROM predictions GROUP BY kind"
                )
            }
            sentiment_by_label = {
                row["label"]: row["n"]
                for row in conn.execute(
                    """
                    SELECT label, COUNT(*) AS n
                    FROM predictions
                    WHERE kind = 'sentiment'
                    GROUP BY label
                    """
                )
            }
            recent = conn.execute(
                "SELECT * FROM predictions ORDER BY id DESC LIMIT 8"
            ).fetchall()
        finally:
            conn.close()
    return {
        "total": total,
        "by_kind": by_kind,
        "sentiment_by_label": sentiment_by_label,
        "recent": [_row_to_dict(r) for r in recent],
    }


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    data = dict(row)
    raw = data.get("details")
    try:
        data["details"] = json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        data["details"] = {}
    return data
