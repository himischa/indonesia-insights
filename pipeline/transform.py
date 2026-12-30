"""Transformation and standardization for BPS provincial datasets."""

import pandas as pd
from pipeline.metadata import resolve_province_code


def parse_numeric_value(raw_val: object, not_applicable: bool = False) -> tuple[float | None, str]:
    """Parse a raw BPS cell value into (float | None, status)."""
    if pd.isna(raw_val):
        return None, ("not_applicable" if not_applicable else "unavailable")

    text = str(raw_val).strip()
    if text in ("", "-", "na", "N/A"):
        return None, ("not_applicable" if not_applicable else "unavailable")

    status = "final"
    if "(**)" in text:
        text = text.replace("(**)", "").strip()
        status = "preliminary"

    try:
        return float(text), status
    except ValueError as exc:
        raise ValueError(f"Cannot parse numeric value from {raw_val!r}") from exc


def transform_grdp_growth(df: pd.DataFrame) -> list[dict]:
    """Transform GRDP growth rate (2025, Annual)."""
    records = []
    for _, row in df.iterrows():
        province_code = resolve_province_code(row["province_raw"])
        value, status = parse_numeric_value(row["grdp_growth_raw"])
        records.append({
            "province_code": province_code,
            "year": 2025,
            "reference_period": "Annual",
            "indicator_code": "GRDP_GROWTH_ADHK",
            "value": value,
            "source_id": "BPS_GRDP_GROWTH_2025",
            "status": status,
        })
    return records


def transform_population(df: pd.DataFrame) -> list[dict]:
    """Transform Population & demographic indicators (2025, June)."""
    col_map = {
        "population_thousand": "POPULATION_THOUSAND",
        "population_growth_rate": "POPULATION_GROWTH_RATE",
        "population_share_pct": "POPULATION_SHARE_PCT",
        "population_density": "POPULATION_DENSITY",
        "population_sex_ratio": "POPULATION_SEX_RATIO",
    }
    records = []
    for _, row in df.iterrows():
        province_code = resolve_province_code(row["province_raw"])
        for col_name, indicator_code in col_map.items():
            value, status = parse_numeric_value(row[col_name])
            records.append({
                "province_code": province_code,
                "year": 2025,
                "reference_period": "June",
                "indicator_code": indicator_code,
                "value": value,
                "source_id": "BPS_POPULATION_2025",
                "status": status,
            })
    return records


def transform_poverty(df: pd.DataFrame) -> list[dict]:
    """Transform Poverty Rate P0 (2025, March & September; skip empty Annual placeholders)."""
    col_map = {
        "urban_March": ("POVERTY_RATE_URBAN", "March"),
        "urban_September": ("POVERTY_RATE_URBAN", "September"),
        "rural_March": ("POVERTY_RATE_RURAL", "March"),
        "rural_September": ("POVERTY_RATE_RURAL", "September"),
        "total_March": ("POVERTY_RATE_TOTAL", "March"),
        "total_September": ("POVERTY_RATE_TOTAL", "September"),
    }
    records = []
    for _, row in df.iterrows():
        province_code = resolve_province_code(row["province_raw"])
        for col_name, (indicator_code, ref_period) in col_map.items():
            # DKI Jakarta (31) is 100% urban, so rural poverty is officially not applicable
            is_dki_rural = province_code == "31" and indicator_code == "POVERTY_RATE_RURAL"
            value, status = parse_numeric_value(row[col_name], not_applicable=is_dki_rural)
            records.append({
                "province_code": province_code,
                "year": 2025,
                "reference_period": ref_period,
                "indicator_code": indicator_code,
                "value": value,
                "source_id": "BPS_POVERTY_P0_2025",
                "status": status,
            })
    return records


def transform_unemployment(df: pd.DataFrame) -> list[dict]:
    """Transform Open Unemployment Rate TPT (2025, February & August; skip empty Annual)."""
    records = []
    for _, row in df.iterrows():
        province_code = resolve_province_code(row["province_raw"])
        for ref_period in ("February", "August"):
            value, status = parse_numeric_value(row[ref_period])
            records.append({
                "province_code": province_code,
                "year": 2025,
                "reference_period": ref_period,
                "indicator_code": "UNEMPLOYMENT_RATE_TPT",
                "value": value,
                "source_id": "BPS_UNEMPLOYMENT_TPT_2025",
                "status": status,
            })
    return records


def transform_all(extracted: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Transform all extracted datasets into one standardized fact DataFrame."""
    records = []
    records.extend(transform_grdp_growth(extracted["grdp_growth"]))
    records.extend(transform_population(extracted["population"]))
    records.extend(transform_poverty(extracted["poverty"]))
    records.extend(transform_unemployment(extracted["unemployment"]))
    return pd.DataFrame(records)
