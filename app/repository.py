import json
import sqlite3
from contextlib import closing
from pathlib import Path

from app.models import FactoryRun


class FactoryRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def create(self, run: FactoryRun) -> FactoryRun:
        payload = json.dumps(run.model_dump(mode="json"), ensure_ascii=False)
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.execute(
                """
                INSERT INTO factory_runs (id, created_at, payload_json)
                VALUES (?, ?, ?)
                """,
                (run.id, run.created_at.isoformat(), payload),
            )
            connection.commit()
        return run

    def list_runs(self) -> list[FactoryRun]:
        with closing(sqlite3.connect(self.database_path)) as connection:
            rows = connection.execute(
                """
                SELECT payload_json
                FROM factory_runs
                ORDER BY created_at DESC
                """
            ).fetchall()
        return [FactoryRun.model_validate(json.loads(row[0])) for row in rows]

    def _initialize(self) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS factory_runs (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            connection.commit()
