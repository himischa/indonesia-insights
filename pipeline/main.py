"""Main entry point for the Indonesia Insights CSV -> SQLite ETL pipeline."""

import argparse
import json
from pathlib import Path

from pipeline.extract import extract_all
from pipeline.load import load_to_sqlite
from pipeline.metadata import load_sources
from pipeline.transform import transform_all
from pipeline.validate import validate_facts


def run_pipeline(
    raw_dir: Path = Path("data/raw"),
    metadata_path: Path = Path("data/metadata/source_inventory.json"),
    processed_dir: Path = Path("data/processed"),
    db_path: Path = Path("database/indonesia_insights.db"),
    schema_path: Path = Path("database/schema.sql"),
) -> dict:
    """Execute Extract -> Transform -> Validate -> Load in sequence."""
    print("1. Extracting raw CSV files...")
    extracted = extract_all(raw_dir=raw_dir)
    for name, df in extracted.items():
        print(f"   - {name}: {len(df)} rows")

    print("2. Transforming to standardized format...")
    facts_df = transform_all(extracted)
    print(f"   - Total transformed rows: {len(facts_df)}")

    print("3. Validating data quality...")
    sources = load_sources(metadata_path=metadata_path)
    valid_source_ids = {s["source_id"] for s in sources}
    report = validate_facts(facts_df, valid_source_ids=valid_source_ids)
    print(f"   - Validation passed ({report['numeric_rows']} numeric, {report['null_rows']} null, {report['warning_count']} warnings)")

    processed_dir.mkdir(parents=True, exist_ok=True)
    facts_df.to_csv(processed_dir / "regional_indicators.csv", index=False)
    (processed_dir / "validation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("4. Loading into SQLite...")
    counts = load_to_sqlite(facts_df, sources=sources, db_path=db_path, schema_path=schema_path)
    print(f"   - Database row counts: {counts}")

    return {"report": report, "counts": counts}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Indonesia Insights ETL pipeline.")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--db-path", type=Path, default=Path("database/indonesia_insights.db"))
    args = parser.parse_args()
    run_pipeline(raw_dir=args.raw_dir, db_path=args.db_path)


if __name__ == "__main__":
    main()
