import hashlib
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo
import config


def _connect():
    conn = sqlite3.connect(config.DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS posted_articles (
            url TEXT PRIMARY KEY,
            title_hash TEXT NOT NULL,
            source_name TEXT,
            published_date TEXT,
            blogger_status TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def _hash_title(title: str) -> str:
    normalized = " ".join(title.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def is_already_processed(url: str, title: str = "") -> bool:
    conn = _connect()
    try:
        cur = conn.execute("SELECT 1 FROM posted_articles WHERE url = ?", (url,))
        if cur.fetchone():
            return True
        if title:
            th = _hash_title(title)
            cur = conn.execute(
                "SELECT 1 FROM posted_articles WHERE title_hash = ?", (th,)
            )
            if cur.fetchone():
                return True
        return False
    finally:
        conn.close()


def is_already_posted(url: str, title: str = "") -> bool:
    conn = _connect()
    try:
        cur = conn.execute(
            "SELECT 1 FROM posted_articles WHERE url = ? AND blogger_status IN ('PUBLISHED', 'DRAFT')",
            (url,),
        )
        if cur.fetchone():
            return True
        if title:
            th = _hash_title(title)
            cur = conn.execute(
                "SELECT 1 FROM posted_articles WHERE title_hash = ? AND blogger_status IN ('PUBLISHED', 'DRAFT')",
                (th,),
            )
            if cur.fetchone():
                return True
        return False
    finally:
        conn.close()


def mark_as_processed(
    url: str,
    title: str,
    source_name: str,
    published_date: str,
    blogger_status: str,
):
    conn = _connect()
    try:
        now_iso = datetime.now(ZoneInfo(config.TIMEZONE)).isoformat()
        conn.execute(
            """
            INSERT OR REPLACE INTO posted_articles
            (url, title_hash, source_name, published_date, blogger_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                url,
                _hash_title(title),
                source_name,
                published_date,
                blogger_status,
                now_iso,
            ),
        )
        conn.commit()
    finally:
        conn.close()
