from pathlib import Path

import aiosqlite

APP_ROOT = Path(__file__).resolve().parents[2]
freedom_data =APP_ROOT/ "data/database.db"
limit_data =APP_ROOT/ "data/tools.db"

limit_data.parent.mkdir(parents=True, exist_ok=True)

async def init_sqlite():
    async with aiosqlite.connect(limit_data) as db:
        await db.execute("PRAGMA journal_mode=WAL")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS calendar(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                open_id TEXT NOT NULL,
                content TEXT NOT NULL,
                event_date  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_calendar_user_date
            ON calendar(open_id, event_date)
        """)

        print("SQLite初始化完成")
        await db.commit()
