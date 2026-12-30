"""Data validation rules and quality reporting for standardized fact records."""

import pandas as pd
from pipeline.metadata import INDICATORS, PROVINCES

REQUIRED_COLUMNS = [
    "province_code",
    "year",
    "reference_period",
    "indicator_code",
    "value",
    "source_id",
    "status",
]

BOUNDED_0_100 = {
    "POVERTY_RATE_TOTAL",
    "POVERTY_RATE_URBAN",
    "POVERTY_RATE_RURAL",
    "UNEMPLOYMENT_RATE_TPT",
    "POPULATION_SHARE_PCT",
}
GROWTH_INDICATORS = {"GRDP_GROWTH_ADHK", "POPULATION_GROWTH_RATE"}
POSITIVE_INDICATORS = {"POPULATION_THOUSAND", "POPULATION_DENSITY", "POPULATION_SEX_RATIO"}


class ValidationError(Exception):
    """Raised when one or more hard data-quality checks fail."""


def validate_facts(df: pd.DataFrame, valid_source_ids: set[str]) -> dict:
    """Validate transformed fact records and return a structured quality report."""
    errors: list[str] = []
    warnings: list[str] = []

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        raise ValidationError(f"Missing required columns: {missing_cols}")

    key_cols = ["province_code", "year", "reference_period", "indicator_code"]
    for col in key_cols + ["source_id", "status"]:
        if df[col].isna().any():
            errors.append(f"Null values found in required column '{col}'")

    valid_provinces = {p["province_code"] for p in PROVINCES}
    unknown_provs = set(df["province_code"].dropna()) - valid_provinces
    if unknown_provs:
        errors.append(f"Unknown province_code(s): {sorted(unknown_provs)}")

    valid_indicators = {i["indicator_code"] for i in INDICATORS}
    unknown_inds = set(df["indicator_code"].dropna()) - valid_indicators
    if unknown_inds:
        errors.append(f"Unknown indicator_code(s): {sorted(unknown_inds)}")

    unknown_sources = set(df["source_id"].dropna()) - valid_source_ids
    if unknown_sources:
        errors.append(f"Unknown source_id(s): {sorted(unknown_sources)}")

    dupes = df[df.duplicated(subset=key_cols, keep=False)]
    if not dupes.empty:
        errors.append(f"Found {len(dupes)} duplicate records on {key_cols}")

    # Indicator-specific value checks
    for idx, row in df.iterrows():
        val = row["value"]
        ind = row["indicator_code"]
        status = row["status"]

        if pd.isna(val):
            if status not in ("unavailable", "not_applicable"):
                errors.append(f"Row {idx}: NULL value must have status 'unavailable' or 'not_applicable', got {status!r}")
            continue

        if ind in BOUNDED_0_100 and not (0.0 <= val <= 100.0):
            errors.append(f"Row {idx}: {ind} value {val} outside [0, 100]")
        elif ind in GROWTH_INDICATORS and not (-100.0 <= val <= 100.0):
            errors.append(f"Row {idx}: {ind} value {val} outside [-100, 100]")
        elif ind in POSITIVE_INDICATORS and val <= 0:
            errors.append(f"Row {idx}: {ind} value {val} must be > 0")

    # Coverage summary (provinces only, excluding national '00')
    prov_df = df[df["province_code"] != "00"]
    coverage = []
    for (ind, yr, ref), grp in prov_df.groupby(["indicator_code", "year", "reference_period"]):
        non_null = int(grp["value"].notna().sum())
        total = int(len(grp))
        if non_null < 38:
            warnings.append(f"{ind} ({yr} {ref}): {non_null}/38 provinces have numeric values")
        coverage.append({
            "indicator_code": ind,
            "year": int(yr),
            "reference_period": ref,
            "total_province_rows": total,
            "non_null_provinces": non_null,
            "missing_or_na": total - non_null,
        })

    report = {
        "total_rows": int(len(df)),
        "numeric_rows": int(df["value"].notna().sum()),
        "null_rows": int(df["value"].isna().sum()),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "coverage": coverage,
    }

    if errors:
        raise ValidationError("Validation failed:\n- " + "\n- ".join(errors))

    return report
