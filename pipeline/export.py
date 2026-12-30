"""Export dashboard-ready JSON files from SQLite."""

import argparse
import json
import math
import sqlite3
from pathlib import Path


def _clean_value(val: object) -> float | None:
    """Ensure SQLite NULL or NaN becomes JSON null (None)."""
    if val is None:
        return None
    f = float(val)
    return None if math.isnan(f) else f


def export_dashboard_json(
    db_path: Path = Path("database/indonesia_insights.db"),
    out_dir: Path = Path("dashboard/assets/data"),
    validation_report_path: Path = Path("data/processed/validation_report.json"),
) -> dict[str, Path]:
    """Query SQLite and write metadata.json and observations.json for the static frontend."""
    out_dir.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row

        provinces = [dict(r) for r in conn.execute(
            "SELECT province_code, province_name, island_group, is_national, valid_from, valid_to "
            "FROM dim_province ORDER BY province_code"
        )]

        indicators = [dict(r) for r in conn.execute(
            "SELECT indicator_code, indicator_name, unit, frequency, definition, calculation_notes "
            "FROM dim_indicator ORDER BY indicator_code"
        )]

        sources = [dict(r) for r in conn.execute(
            "SELECT source_id, organization, dataset_title, source_url, download_date, reference_period, notes "
            "FROM dim_source ORDER BY source_id"
        )]

        periods = [dict(r) for r in conn.execute(
            "SELECT DISTINCT indicator_code, year, reference_period "
            "FROM fact_regional_indicators ORDER BY indicator_code, year, reference_period"
        )]

        raw_obs = conn.execute(
            """
            SELECT
                f.province_code,
                p.province_name,
                p.island_group,
                p.is_national,
                f.year,
                f.reference_period,
                f.indicator_code,
                i.indicator_name,
                i.unit,
                f.value,
                f.source_id,
                f.status
            FROM fact_regional_indicators f
            JOIN dim_province p ON f.province_code = p.province_code
            JOIN dim_indicator i ON f.indicator_code = i.indicator_code
            ORDER BY f.indicator_code, f.year, f.reference_period, f.province_code
            """
        ).fetchall()

    observations = []
    for r in raw_obs:
        item = dict(r)
        item["value"] = _clean_value(item["value"])
        item["is_national"] = bool(item["is_national"])
        observations.append(item)

    validation_summary = {}
    if validation_report_path.exists():
        validation_summary = json.loads(validation_report_path.read_text(encoding="utf-8"))

    metadata_payload = {
        "provinces": provinces,
        "indicators": indicators,
        "sources": sources,
        "available_periods": periods,
        "validation_summary": validation_summary,
    }

    national_kpis = [o for o in observations if o["is_national"]]
    observations_payload = {
        "national_kpis": national_kpis,
        "observations": observations,
    }

    metadata_file = out_dir / "metadata.json"
    observations_file = out_dir / "observations.json"

    metadata_file.write_text(json.dumps(metadata_payload, indent=2, allow_nan=False), encoding="utf-8")
    observations_file.write_text(json.dumps(observations_payload, indent=2, allow_nan=False), encoding="utf-8")

    print(f"Exported {len(observations)} observations -> {observations_file}")
    print(f"Exported metadata -> {metadata_file}")
    return {"metadata": metadata_file, "observations": observations_file}


def main() -> None:
    parser = argparse.ArgumentParser(description="Export dashboard JSON from SQLite.")
    parser.add_argument("--db-path", type=Path, default=Path("database/indonesia_insights.db"))
    parser.add_argument("--out-dir", type=Path, default=Path("dashboard/assets/data"))
    args = parser.parse_args()
    export_dashboard_json(db_path=args.db_path, out_dir=args.out_dir)


if __name__ == "__main__":
    main()
