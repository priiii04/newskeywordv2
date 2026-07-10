import sqlite3, json
from pathlib import Path
from datetime import datetime, timezone

DB = Path("ott_intelligence.db")

def connect():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS snapshots(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        cache_key TEXT NOT NULL,
        payload TEXT NOT NULL
    )""")
    con.commit()
    return con

def save_snapshot(cache_key, payload):
    with connect() as con:
        con.execute("INSERT INTO snapshots(created_at, cache_key, payload) VALUES(?,?,?)",
                    (datetime.now(timezone.utc).isoformat(), cache_key, json.dumps(payload)))

def latest_snapshot(cache_key):
    with connect() as con:
        row = con.execute(
            "SELECT payload, created_at FROM snapshots WHERE cache_key=? ORDER BY id DESC LIMIT 1",
            (cache_key,)
        ).fetchone()
    return (json.loads(row[0]), row[1]) if row else (None, None)
