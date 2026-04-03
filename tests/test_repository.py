import sqlite3
from contextlib import closing
from pathlib import Path

from app.repository import FactoryRepository


def test_repository_enables_wal_mode(tmp_path):
    db_path = Path(tmp_path / "test.db")
    FactoryRepository(db_path)

    with closing(sqlite3.connect(db_path)) as conn:
        result = conn.execute("PRAGMA journal_mode").fetchone()

    assert result[0] == "wal"


def test_repository_list_runs_returns_empty_for_new_db(tmp_path):
    db_path = Path(tmp_path / "test.db")
    repo = FactoryRepository(db_path)

    runs = repo.list_runs()

    assert runs == []
