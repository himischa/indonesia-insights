"""Initialize the SQLite database from database/schema.sql."""

import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path("database/indonesia_insights.db")
DEFAULT_SCHEMA_PATH = Path("database/schema.sql")


def init_db(db_path: Path = DEFAULT_DB_PATH, schema_path: Path = DEFAULT_SCHEMA_PATH) -> None:
    """Create database tables and indexes from schema.sql."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = schema_path.read_text(encoding="utf-8")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)

    print(f"Database initialized at {db_path}")


if __name__ == "__main__":
    init_db()
