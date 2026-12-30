"""Extraction functions for raw BPS CSV files."""

from pathlib import Path
import pandas as pd


def _find_csv(raw_dir: Path, prefix: str) -> Path:
    """Locate a single CSV file in raw_dir matching the given filename prefix."""
    matches = sorted(raw_dir.glob(f"{prefix}*.csv"))
    if not matches:
        raise FileNotFoundError(f"No CSV file starting with {prefix!r} found in {raw_dir}")
    if len(matches) > 1:
        raise ValueError(f"Multiple CSV files starting with {prefix!r} found in {raw_dir}: {matches}")
    return matches[0]


def _drop_footer_rows(df: pd.DataFrame, province_col: str) -> pd.DataFrame:
    """Stop at blank rows or 'Keterangan' footnote markers."""
    mask_stop = df[province_col].isna() | (df[province_col].astype(str).str.strip().str.lower() == "keterangan")
    if mask_stop.any():
        first_stop = mask_stop.idxmax()
        df = df.loc[: first_stop - 1].copy()
    return df


def extract_grdp_growth(raw_dir: Path) -> pd.DataFrame:
    """Extract GRDP growth rate (2010 constant prices, 2025)."""
    path = _find_csv(raw_dir, "Growth Rate of Gross Regional Domestic Product")
    df = pd.read_csv(path, encoding="utf-8-sig")
    expected_cols = ["Provinsi", "Growth Rate of Gross Domestic Product/Gross Regional Domestic Product at 2010 Constant Market Prices"]
    if list(df.columns) != expected_cols:
        raise ValueError(f"Unexpected columns in {path.name}: {list(df.columns)}")
    df = _drop_footer_rows(df, "Provinsi")
    df.columns = ["province_raw", "grdp_growth_raw"]
    return df


def extract_population(raw_dir: Path) -> pd.DataFrame:
    """Extract Population and demographic indicators (2025 mid-year projection)."""
    path = _find_csv(raw_dir, "Population, Population Growth Rate")
    df = pd.read_csv(path, encoding="utf-8-sig")
    expected_cols = [
        "Provinsi",
        "Population (Thousand)",
        "Population Growth Rate",
        "Percentage of Total Population",
        "Population Density per sq.km (Km2)",
        "Population Sex Ratio",
    ]
    if list(df.columns) != expected_cols:
        raise ValueError(f"Unexpected columns in {path.name}: {list(df.columns)}")
    df = _drop_footer_rows(df, "Provinsi")
    df.columns = [
        "province_raw",
        "population_thousand",
        "population_growth_rate",
        "population_share_pct",
        "population_density",
        "population_sex_ratio",
    ]
    return df


def extract_poverty(raw_dir: Path) -> pd.DataFrame:
    """Extract Percentage of Poor Population P0 (2025, 5-row header)."""
    path = _find_csv(raw_dir, "Percentage of Poor Population")
    df = pd.read_csv(path, encoding="utf-8-sig", skiprows=5, header=None)
    if df.shape[1] != 10:
        raise ValueError(f"Expected 10 columns in {path.name}, got {df.shape[1]}")
    df.columns = [
        "province_raw",
        "urban_March",
        "urban_September",
        "urban_Annual",
        "rural_March",
        "rural_September",
        "rural_Annual",
        "total_March",
        "total_September",
        "total_Annual",
    ]
    return df.dropna(subset=["province_raw"]).copy()


def extract_unemployment(raw_dir: Path) -> pd.DataFrame:
    """Extract Open Unemployment Rate TPT (2025, 4-row header)."""
    path = _find_csv(raw_dir, "Unemployment Rate by Province")
    df = pd.read_csv(path, encoding="utf-8-sig", skiprows=4, header=None)
    if df.shape[1] != 4:
        raise ValueError(f"Expected 4 columns in {path.name}, got {df.shape[1]}")
    df.columns = ["province_raw", "February", "August", "Annual"]
    return df.dropna(subset=["province_raw"]).copy()


def extract_all(raw_dir: Path = Path("data/raw")) -> dict[str, pd.DataFrame]:
    """Extract all 4 raw BPS datasets into a dictionary of DataFrames."""
    return {
        "grdp_growth": extract_grdp_growth(raw_dir),
        "population": extract_population(raw_dir),
        "poverty": extract_poverty(raw_dir),
        "unemployment": extract_unemployment(raw_dir),
    }
