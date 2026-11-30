"""
Illinois Hospital Access & Quality — data preparation
------------------------------------------------------
Joins CMS hospital data with Census county population estimates,
computes hospitals per 100,000 residents for all 102 Illinois counties,
runs SQL summaries in SQLite, and exports a clean CSV for Tableau.

Put this file in the same folder as:
  - Hospital_General_Information.csv   (CMS)
  - co-est2025-alldata.csv             (U.S. Census Bureau)
Then run:  python3 il_hospital_access.py
"""

import sqlite3
import pandas as pd

HOSPITAL_FILE = "Hospital_General_Information.csv"
CENSUS_FILE = "co-est2025-alldata.csv"
OUTPUT_FILE = "il_county_hospital_access.csv"
POP_COLUMN = "POPESTIMATE2025"   # latest Census estimate (July 1, 2025)


def county_key(name: str) -> str:
    """Standardize county names so both files match.
    'McHenry County' -> 'MCHENRY', 'MC HENRY' -> 'MCHENRY',
    'St. Clair County' -> 'STCLAIR', 'DU PAGE' -> 'DUPAGE'."""
    name = str(name).upper().replace(" COUNTY", "")
    return name.replace(".", "").replace(" ", "").strip()


# ---------- Step 1: hospitals in Illinois ----------
hosp = pd.read_csv(HOSPITAL_FILE, dtype=str)
hosp = hosp[hosp["State"] == "IL"].copy()
print(f"Illinois hospitals in CMS file: {len(hosp)}")

# "Not Available" ratings become missing values, not zeros
hosp["rating"] = pd.to_numeric(hosp["Hospital overall rating"], errors="coerce")
hosp["county_key"] = hosp["County/Parish"].map(county_key)

hosp_by_county = (
    hosp.groupby("county_key")
    .agg(
        hospitals=("Facility ID", "nunique"),
        rated_hospitals=("rating", "count"),
        avg_rating=("rating", "mean"),
    )
    .reset_index()
)

# ---------- Step 2: Illinois county population ----------
census = pd.read_csv(CENSUS_FILE, encoding="latin-1", dtype={"STATE": str, "COUNTY": str})
# SUMLEV 50 = county rows; STATE 17 = Illinois
pop = census[(census["SUMLEV"] == 50) & (census["STATE"].astype(int) == 17)].copy()
pop = pop[["CTYNAME", POP_COLUMN]].rename(columns={"CTYNAME": "county_name", POP_COLUMN: "population"})
pop["county_key"] = pop["county_name"].map(county_key)
print(f"Illinois counties in Census file: {len(pop)}")  # should be 102

# ---------- Step 3: join (keep all 102 counties) ----------
df = pop.merge(hosp_by_county, on="county_key", how="left")
df["hospitals"] = df["hospitals"].fillna(0).astype(int)
df["rated_hospitals"] = df["rated_hospitals"].fillna(0).astype(int)
df["hospitals_per_100k"] = (df["hospitals"] / df["population"] * 100_000).round(2)
df["state"] = "IL"

# Check: any hospital county that did not match a Census county?
unmatched = set(hosp_by_county["county_key"]) - set(pop["county_key"])
print("Unmatched hospital counties:", unmatched or "none")

# ---------- Step 4: SQL summaries ----------
con = sqlite3.connect(":memory:")
df.to_sql("county_access", con, index=False)

queries = {
    "Counties with no hospital (largest population first)": """
        SELECT county_name, population
        FROM county_access
        WHERE hospitals = 0
        ORDER BY population DESC;
    """,
    "Lowest hospital access among counties with 50,000+ residents": """
        SELECT county_name, population, hospitals, hospitals_per_100k
        FROM county_access
        WHERE population >= 50000
        ORDER BY hospitals_per_100k ASC
        LIMIT 10;
    """,
    "Statewide totals": """
        SELECT COUNT(*)                                   AS counties,
               SUM(hospitals)                             AS hospitals,
               SUM(CASE WHEN hospitals = 0 THEN 1 END)    AS counties_without_hospital,
               SUM(CASE WHEN hospitals = 0 THEN population END) AS residents_in_no_hospital_counties,
               ROUND(SUM(hospitals) * 100000.0 / SUM(population), 2) AS hospitals_per_100k_statewide
        FROM county_access;
    """,
}

for title, sql in queries.items():
    print(f"\n=== {title} ===")
    print(pd.read_sql_query(sql, con).to_string(index=False))

con.close()

# ---------- Step 5: export for Tableau ----------
cols = ["state", "county_name", "population", "hospitals", "rated_hospitals",
        "avg_rating", "hospitals_per_100k"]
df[cols].sort_values("county_name").to_csv(OUTPUT_FILE, index=False)
print(f"\nSaved {OUTPUT_FILE} ({len(df)} rows)")
