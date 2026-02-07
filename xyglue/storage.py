"""Storage — persistence layer for XYGLUE data."""

import json
from typing import Any

import aiosqlite


class Storage:
    """SQLite-based persistence for patterns, templates, and ground records."""

    def __init__(self, db_path: str = "xyglue.db") -> None:
        self.db_path = db_path
        self._db: aiosqlite.Connection | None = None

    async def initialize(self) -> None:
        self._db = await aiosqlite.connect(self.db_path)
        await self._db.executescript("""
            CREATE TABLE IF NOT EXISTS patterns (
                id TEXT PRIMARY KEY,
                name TEXT,
                data TEXT,
                created_at REAL
            );
            CREATE TABLE IF NOT EXISTS templates (
                id TEXT PRIMARY KEY,
                domain TEXT,
                data TEXT,
                created_at REAL
            );
            CREATE TABLE IF NOT EXISTS ground_records (
                id TEXT PRIMARY KEY,
                run_id TEXT,
                domain TEXT,
                data TEXT,
                created_at REAL
            );
        """)

    async def save_json(
        self, table: str, id: str, data: dict[str, Any], **extra: Any
    ) -> None:
        if not self._db:
            return
        cols = ["id", "data"] + list(extra.keys())
        vals = [id, json.dumps(data)] + list(extra.values())
        placeholders = ",".join(["?"] * len(vals))
        col_str = ",".join(cols)
        await self._db.execute(
            f"INSERT OR REPLACE INTO {table} ({col_str}) VALUES ({placeholders})",
            vals,
        )
        await self._db.commit()

    async def load_json(self, table: str, id: str) -> dict[str, Any] | None:
        if not self._db:
            return None
        async with self._db.execute(
            f"SELECT data FROM {table} WHERE id = ?", [id]
        ) as cursor:
            row = await cursor.fetchone()
            return json.loads(row[0]) if row else None

    async def close(self) -> None:
        if self._db:
            await self._db.close()
            self._db = None
