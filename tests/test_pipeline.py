"""Automated tests for the Indonesia Insights ETL pipeline."""

import json
import sqlite3
from pathlib import Path
import pandas as pd
import pytest

from pipeline.export import export_dashboard_json
from pipeline.extract import extract_all
from pipeline.main import run_pipeline
from pipeline.metadata import resolve_province_code
from pipeline.transform import parse_numeric_value
from pipeline.validate import ValidationError, validate_facts


def test_province_mapping():
    assert resolve_province_code("Aceh") == "11"
    assert resolve_province_code("KEP. BANGKA BELITUNG") == "19"
    assert resolve_province_code("Kepulauan Riau") == "21"
    assert resolve_province_code("KEP. RIAU") == "21"
    assert resolve_province_code("INDONESIA") == "00"
    with pytest.raises(ValueError):
        resolve_province_code("Unknown Province")


def test_numeric_and_missing_parsing():
    assert parse_numeric_value("2.97 (**)") == (2.97, "preliminary")
    assert parse_numeric_value("-21.8 (**)") == (-21.8, "preliminary")
    assert parse_numeric_value("12.33") == (12.33, "final")
    assert parse_numeric_value("-") == (None, "unavailable")
    assert parse_numeric_value("-", not_applicable=True) == (None, "not_applicable")


def test_csv_extraction_counts():
    extracted = extract_all(Path("data/raw"))
    assert len(extracted["grdp_growth"]) == 38
    assert len(extracted["population"]) == 39
    assert len(extracted["poverty"]) == 39
    assert len(extracted["unemployment"]) == 39
    # Ensure Keterangan footnotes were stripped
    assert not extracted["grdp_growth"]["province_raw"].str.contains("Keterangan", case=False).any()


def test_validation_allows_negative_growth():
    df = pd.DataFrame([{
        "province_code": "94",
        "year": 2025,
        "reference_period": "Annual",
        "indicator_code": "GRDP_GROWTH_ADHK",
        "value": -21.8,
        "source_id": "BPS_GRDP_GROWTH_2025",
        "status": "preliminary",
    }])
    report = validate_facts(df, valid_source_ids={"BPS_GRDP_GROWTH_2025"})
    assert report["error_count"] == 0


def test_validation_rejects_duplicates_and_bad_nulls():
    base = {
        "province_code": "11",
        "year": 2025,
        "reference_period": "Annual",
        "indicator_code": "GRDP_GROWTH_ADHK",
        "value": 2.97,
        "source_id": "BPS_GRDP_GROWTH_2025",
        "status": "preliminary",
    }
    with pytest.raises(ValidationError):
        validate_facts(pd.DataFrame([base, base]), valid_source_ids={"BPS_GRDP_GROWTH_2025"})

    bad_null = {**base, "value": None, "status": "final"}
    with pytest.raises(ValidationError):
        validate_facts(pd.DataFrame([bad_null]), valid_source_ids={"BPS_GRDP_GROWTH_2025"})


def test_end_to_end_pipeline_idempotent(tmp_path: Path):
    db_path = tmp_path / "test.db"
    processed_dir = tmp_path / "processed"

    res1 = run_pipeline(processed_dir=processed_dir, db_path=db_path)
    res2 = run_pipeline(processed_dir=processed_dir, db_path=db_path)

    assert res1["counts"] == res2["counts"]
    assert res2["counts"]["fact_regional_indicators"] == 545

    with sqlite3.connect(db_path) as conn:
        dki_rural = conn.execute(
            """
            SELECT value, status FROM fact_regional_indicators
            WHERE province_code = '31' AND indicator_code = 'POVERTY_RATE_RURAL'
            """
        ).fetchall()
        assert len(dki_rural) == 2
        assert all(val is None and status == "not_applicable" for val, status in dki_rural)


def test_export_json_valid_and_preserves_nulls(tmp_path: Path):
    db_path = tmp_path / "test.db"
    processed_dir = tmp_path / "processed"
    out_dir = tmp_path / "json"

    run_pipeline(processed_dir=processed_dir, db_path=db_path)
    paths = export_dashboard_json(
        db_path=db_path,
        out_dir=out_dir,
        validation_report_path=processed_dir / "validation_report.json",
    )

    meta = json.loads(paths["metadata"].read_text(encoding="utf-8"))
    obs = json.loads(paths["observations"].read_text(encoding="utf-8"))

    assert len(meta["provinces"]) == 39
    assert len(meta["indicators"]) == 10
    assert len(obs["observations"]) == 545

    dki_rural = [
        o for o in obs["observations"]
        if o["province_code"] == "31" and o["indicator_code"] == "POVERTY_RATE_RURAL"
    ]
    assert len(dki_rural) == 2
    assert all(o["value"] is None and o["status"] == "not_applicable" for o in dki_rural)
