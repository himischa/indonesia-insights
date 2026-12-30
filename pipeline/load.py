"""Idempotent SQLite loader for dimensions and validated fact records."""

import sqlite3
from pathlib import Path
import pandas as pd

from database.init_db import init_db
from pipeline.metadata import INDICATORS, PROVINCES


def load_to_sqlite(
    facts_df: pd.DataFrame,
    sources: list[dict],
    db_path: Path = Path("database/indonesia_insights.db"),
    schema_path: Path = Path("database/schema.sql"),
) -> dict[str, int]:
    """Initialize schema if needed and idempotently load dimensions and facts."""
    init_db(db_path=db_path, schema_path=schema_path)

    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")

        conn.executemany(
            """
            INSERT OR REPLACE INTO dim_province
                (province_code, province_name, island_group, is_national, valid_from, valid_to)
            VALUES
                (:province_code, :province_name, :island_group, :is_national, :valid_from, :valid_to)
            """,
            PROVINCES,
        )

        conn.executemany(
            """
            INSERT OR REPLACE INTO dim_indicator
                (indicator_code, indicator_name, unit, frequency, definition, calculation_notes)
            VALUES
                (:indicator_code, :indicator_name, :unit, :frequency, :definition, :calculation_notes)
            """,
            INDICATORS,
        )

        conn.executemany(
            """
            INSERT OR REPLACE INTO dim_source
                (source_id, organization, dataset_title, source_url, download_date, reference_period, notes)
            VALUES
                (:source_id, :organization, :dataset_title, :source_url, :download_date, :reference_period, :notes)
            """,
            sources,
        )

        fact_rows = [
            (
                row["province_code"],
                int(row["year"]),
                row["reference_period"],
                row["indicator_code"],
                None if pd.isna(row["value"]) else float(row["value"]),
                row["source_id"],
                row["status"],
            )
            for _, row in facts_df.iterrows()
        ]

        conn.executemany(
            """
            INSERT INTO fact_regional_indicators
                (province_code, year, reference_period, indicator_code, value, source_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(province_code, year, reference_period, indicator_code)
            DO UPDATE SET
                value = excluded.value,
                source_id = excluded.source_id,
                status = excluded.status
            """,
            fact_rows,
        )

        counts = {
            "dim_province": conn.execute("SELECT COUNT(*) FROM dim_province").fetchone()[0],
            "dim_indicator": conn.execute("SELECT COUNT(*) FROM dim_indicator").fetchone()[0],
            "dim_source": conn.execute("SELECT COUNT(*) FROM dim_source").fetchone()[0],
            "fact_regional_indicators": conn.execute("SELECT COUNT(*) FROM fact_regional_indicators").fetchone()[0],
        }

    return counts
