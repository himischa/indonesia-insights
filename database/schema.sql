-- Indonesia Insights: SQLite Dimensional Schema
-- Supports provincial & national observations across multiple years and reference periods.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS dim_province (
    province_code TEXT PRIMARY KEY,
    province_name TEXT NOT NULL,
    island_group  TEXT NOT NULL,
    is_national   INTEGER NOT NULL DEFAULT 0 CHECK (is_national IN (0, 1)),
    valid_from    INTEGER,
    valid_to      INTEGER
);

CREATE TABLE IF NOT EXISTS dim_indicator (
    indicator_code    TEXT PRIMARY KEY,
    indicator_name    TEXT NOT NULL,
    unit              TEXT NOT NULL,
    frequency         TEXT NOT NULL,
    definition        TEXT NOT NULL,
    calculation_notes TEXT
);

CREATE TABLE IF NOT EXISTS dim_source (
    source_id        TEXT PRIMARY KEY,
    organization     TEXT NOT NULL,
    dataset_title    TEXT NOT NULL,
    source_url       TEXT NOT NULL,
    download_date    TEXT NOT NULL,
    reference_period TEXT NOT NULL,
    notes            TEXT
);

CREATE TABLE IF NOT EXISTS fact_regional_indicators (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    province_code    TEXT NOT NULL,
    year             INTEGER NOT NULL,
    reference_period TEXT NOT NULL,
    indicator_code   TEXT NOT NULL,
    value            REAL,
    source_id        TEXT NOT NULL,
    status           TEXT NOT NULL DEFAULT 'final'
                     CHECK (status IN ('final', 'preliminary', 'not_applicable', 'unavailable')),
    FOREIGN KEY (province_code)  REFERENCES dim_province(province_code),
    FOREIGN KEY (indicator_code) REFERENCES dim_indicator(indicator_code),
    FOREIGN KEY (source_id)      REFERENCES dim_source(source_id),
    UNIQUE (province_code, year, reference_period, indicator_code)
);

CREATE INDEX IF NOT EXISTS idx_fact_indicator_year
    ON fact_regional_indicators (indicator_code, year, reference_period);

CREATE INDEX IF NOT EXISTS idx_fact_province
    ON fact_regional_indicators (province_code);
