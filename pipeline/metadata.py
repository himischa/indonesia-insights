"""Reference dimensions and controlled mappings for Indonesia Insights."""

import json
from pathlib import Path

# Official BPS province codes (38 provinces + 00 Indonesia national aggregate)
PROVINCES = [
    {"province_code": "00", "province_name": "Indonesia", "island_group": "National", "is_national": 1, "valid_from": None, "valid_to": None},
    {"province_code": "11", "province_name": "Aceh", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "12", "province_name": "Sumatera Utara", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "13", "province_name": "Sumatera Barat", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "14", "province_name": "Riau", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "15", "province_name": "Jambi", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "16", "province_name": "Sumatera Selatan", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "17", "province_name": "Bengkulu", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "18", "province_name": "Lampung", "island_group": "Sumatra", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "19", "province_name": "Kepulauan Bangka Belitung", "island_group": "Sumatra", "is_national": 0, "valid_from": 2000, "valid_to": None},
    {"province_code": "21", "province_name": "Kepulauan Riau", "island_group": "Sumatra", "is_national": 0, "valid_from": 2002, "valid_to": None},
    {"province_code": "31", "province_name": "DKI Jakarta", "island_group": "Java", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "32", "province_name": "Jawa Barat", "island_group": "Java", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "33", "province_name": "Jawa Tengah", "island_group": "Java", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "34", "province_name": "DI Yogyakarta", "island_group": "Java", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "35", "province_name": "Jawa Timur", "island_group": "Java", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "36", "province_name": "Banten", "island_group": "Java", "is_national": 0, "valid_from": 2000, "valid_to": None},
    {"province_code": "51", "province_name": "Bali", "island_group": "Bali and Nusa Tenggara", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "52", "province_name": "Nusa Tenggara Barat", "island_group": "Bali and Nusa Tenggara", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "53", "province_name": "Nusa Tenggara Timur", "island_group": "Bali and Nusa Tenggara", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "61", "province_name": "Kalimantan Barat", "island_group": "Kalimantan", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "62", "province_name": "Kalimantan Tengah", "island_group": "Kalimantan", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "63", "province_name": "Kalimantan Selatan", "island_group": "Kalimantan", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "64", "province_name": "Kalimantan Timur", "island_group": "Kalimantan", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "65", "province_name": "Kalimantan Utara", "island_group": "Kalimantan", "is_national": 0, "valid_from": 2012, "valid_to": None},
    {"province_code": "71", "province_name": "Sulawesi Utara", "island_group": "Sulawesi", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "72", "province_name": "Sulawesi Tengah", "island_group": "Sulawesi", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "73", "province_name": "Sulawesi Selatan", "island_group": "Sulawesi", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "74", "province_name": "Sulawesi Tenggara", "island_group": "Sulawesi", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "75", "province_name": "Gorontalo", "island_group": "Sulawesi", "is_national": 0, "valid_from": 2000, "valid_to": None},
    {"province_code": "76", "province_name": "Sulawesi Barat", "island_group": "Sulawesi", "is_national": 0, "valid_from": 2004, "valid_to": None},
    {"province_code": "81", "province_name": "Maluku", "island_group": "Maluku", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "82", "province_name": "Maluku Utara", "island_group": "Maluku", "is_national": 0, "valid_from": 1999, "valid_to": None},
    {"province_code": "91", "province_name": "Papua", "island_group": "Papua", "is_national": 0, "valid_from": None, "valid_to": None},
    {"province_code": "92", "province_name": "Papua Barat", "island_group": "Papua", "is_national": 0, "valid_from": 1999, "valid_to": None},
    {"province_code": "93", "province_name": "Papua Selatan", "island_group": "Papua", "is_national": 0, "valid_from": 2022, "valid_to": None},
    {"province_code": "94", "province_name": "Papua Tengah", "island_group": "Papua", "is_national": 0, "valid_from": 2022, "valid_to": None},
    {"province_code": "95", "province_name": "Papua Pegunungan", "island_group": "Papua", "is_national": 0, "valid_from": 2022, "valid_to": None},
    {"province_code": "96", "province_name": "Papua Barat Daya", "island_group": "Papua", "is_national": 0, "valid_from": 2022, "valid_to": None},
]

# Controlled name -> province_code lookup (case-insensitive, including BPS abbreviations)
PROVINCE_ALIASES = {p["province_name"].upper(): p["province_code"] for p in PROVINCES}
PROVINCE_ALIASES.update({
    "KEP. BANGKA BELITUNG": "19",
    "KEP. RIAU": "21",
})

INDICATORS = [
    {
        "indicator_code": "GRDP_GROWTH_ADHK",
        "indicator_name": "GRDP Growth Rate (2010 Constant Prices)",
        "unit": "Percent (%)",
        "frequency": "Annual",
        "definition": "Annual percentage growth rate of Gross Regional Domestic Product at 2010 constant market prices.",
        "calculation_notes": "2025 values are preliminary (**). Negative values represent economic contraction.",
    },
    {
        "indicator_code": "POVERTY_RATE_TOTAL",
        "indicator_name": "Poverty Rate (P0) - Total",
        "unit": "Percent (%)",
        "frequency": "Biannual",
        "definition": "Percentage of population living below the official poverty line (urban + rural combined).",
        "calculation_notes": "Published biannually in Semester 1 (March) and Semester 2 (September).",
    },
    {
        "indicator_code": "POVERTY_RATE_URBAN",
        "indicator_name": "Poverty Rate (P0) - Urban Area",
        "unit": "Percent (%)",
        "frequency": "Biannual",
        "definition": "Percentage of urban population living below the official urban poverty line.",
        "calculation_notes": "Published biannually in Semester 1 (March) and Semester 2 (September).",
    },
    {
        "indicator_code": "POVERTY_RATE_RURAL",
        "indicator_name": "Poverty Rate (P0) - Rural Area",
        "unit": "Percent (%)",
        "frequency": "Biannual",
        "definition": "Percentage of rural population living below the official rural poverty line.",
        "calculation_notes": "Not applicable for DKI Jakarta (100% urban).",
    },
    {
        "indicator_code": "POPULATION_THOUSAND",
        "indicator_name": "Population (Mid-year Projection)",
        "unit": "Thousand People",
        "frequency": "Annual",
        "definition": "Projected mid-year (June) population based on the 2020 Population Census.",
        "calculation_notes": "Indonesia Population Projection 2020-2050.",
    },
    {
        "indicator_code": "POPULATION_GROWTH_RATE",
        "indicator_name": "Population Growth Rate (2020-2025)",
        "unit": "Percent (%)",
        "frequency": "Multi-year",
        "definition": "Annualized population growth rate comparing September 2020 to June 2025.",
        "calculation_notes": "2020 baseline summed from forming regencies/municipalities for split provinces.",
    },
    {
        "indicator_code": "POPULATION_SHARE_PCT",
        "indicator_name": "Share of National Population",
        "unit": "Percent (%)",
        "frequency": "Annual",
        "definition": "Province share of Indonesia's total projected mid-year population.",
        "calculation_notes": "Sums to 100% across all 38 provinces.",
    },
    {
        "indicator_code": "POPULATION_DENSITY",
        "indicator_name": "Population Density",
        "unit": "People per sq.km",
        "frequency": "Annual",
        "definition": "Number of residents per square kilometer of provincial land area.",
        "calculation_notes": "Land area based on Ministerial Decree No. 100.1.1-6117 (9 November 2022).",
    },
    {
        "indicator_code": "POPULATION_SEX_RATIO",
        "indicator_name": "Population Sex Ratio",
        "unit": "Males per 100 Females",
        "frequency": "Annual",
        "definition": "Number of males per 100 females in the projected mid-year population.",
        "calculation_notes": "Values above 100 indicate more males than females.",
    },
    {
        "indicator_code": "UNEMPLOYMENT_RATE_TPT",
        "indicator_name": "Open Unemployment Rate (TPT)",
        "unit": "Percent (%)",
        "frequency": "Biannual",
        "definition": "Percentage of the labor force that is unemployed and actively seeking or available for work.",
        "calculation_notes": "Published biannually in February and August (SAKERNAS).",
    },
]


def resolve_province_code(raw_name: str) -> str:
    """Map a raw BPS province name to its standardized 2-digit province_code."""
    cleaned = " ".join(str(raw_name).strip().upper().split())
    if cleaned not in PROVINCE_ALIASES:
        raise ValueError(f"Unknown province name: {raw_name!r}")
    return PROVINCE_ALIASES[cleaned]


def load_sources(metadata_path: Path = Path("data/metadata/source_inventory.json")) -> list[dict]:
    """Load source metadata records from source_inventory.json."""
    data = json.loads(metadata_path.read_text(encoding="utf-8"))
    return [
        {
            "source_id": s["source_id"],
            "organization": s["organization"],
            "dataset_title": s["dataset_title"],
            "source_url": s["source_url"],
            "download_date": s.get("download_date", data.get("last_updated", "unknown")),
            "reference_period": s["reference_period"],
            "notes": "; ".join(s.get("quirks", [])),
        }
        for s in data["sources"]
    ]
