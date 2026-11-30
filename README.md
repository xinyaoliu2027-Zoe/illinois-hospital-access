# Illinois Hospital Access & Quality Analysis

Where are Illinois's hospital access gaps? This project joins CMS hospital data with U.S. Census population estimates to measure hospital access and quality across all 102 Illinois counties.

**Interactive dashboard:** [Illinois Provider Network Access on Tableau Public](https://public.tableau.com/app/profile/xinyao.liu2365/viz/IllinoisProviderNetworkAccess/Overview)

## Key findings

- **436,379 residents** live in the **25 Illinois counties with no CMS-listed hospital**.
- **Kendall County** (145,470 residents), a fast-growing suburb southwest of Chicago, is the largest county with no hospital.
- Chicago's suburban counties have fewer hospitals per resident than the state as a whole (**1.52 hospitals per 100,000 residents**):

  | County | Population (2025) | Hospitals | Hospitals per 100K |
  |---|---:|---:|---:|
  | Will | 712,253 | 4 | 0.56 |
  | DuPage | 934,298 | 7 | 0.75 |
  | McHenry | 317,751 | 3 | 0.94 |
  | Lake | 719,339 | 7 | 0.97 |
  | Cook | 5,194,625 | 56 | 1.08 |

- **Cook County** holds 56 of the state's 193 hospitals (29%) but averages **2.8 CMS stars**, below most smaller counties. Many high county averages come from just one or two rated hospitals, so the dashboard shows hospital count alongside rating.

## Dashboards

| Dashboard | What it shows |
|---|---|
| **Overview** | Hospitals by county (map) and average CMS star rating by county (bar chart). Clicking a county on the map filters the ratings. |
| **Access Gaps** | Hospitals per 100,000 residents by county, with the key findings and data notes. |

## Method

`il_hospital_access.py` does the data preparation and SQL analysis:

1. **Load CMS hospital data** and keep the 193 Illinois hospitals. Ratings marked "Not Available" become missing values, not zeros.
2. **Load Census county population estimates** and keep Illinois's 102 counties (`SUMLEV = 50`, `STATE = 17`).
3. **Standardize county names** so the two sources match. For example, CMS writes `MC HENRY` and `DU PAGE` while the Census writes `McHenry County` and `DuPage County`; both become `MCHENRY` and `DUPAGE`. The script checks that every hospital county finds a match before joining.
4. **Left-join on all 102 counties** so counties with no hospital are kept with a count of 0, then compute hospitals per 100,000 residents.
5. **Run SQL summaries in SQLite**: counties with no hospital, lowest access among counties with 50,000+ residents, and statewide totals.
6. **Export** `il_county_hospital_access.csv` for Tableau.

## How to run

1. Download the two source files into this folder:
   - [Hospital General Information](https://catalog.data.gov/dataset/hospital-general-information) (CMS) — save as `Hospital_General_Information.csv`
   - [County population totals, 2020–2025](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/co-est2025-alldata.csv) (U.S. Census Bureau) — `co-est2025-alldata.csv`
2. Install the dependency and run the script:

   ```bash
   pip3 install -r requirements.txt
   python3 il_hospital_access.py
   ```

The script prints the SQL results and writes `il_county_hospital_access.csv`.

## Limitations

- Counts **hospitals, not beds or staff**, so a large hospital and a small one count the same.
- Residents often use hospitals in **neighboring counties**, so a county with no hospital is a place to investigate further, not proof of no access.
- Covers only hospitals in the **CMS Hospital General Information** file (Medicare-registered hospitals).
- Small counties can show very high per-capita values from a single hospital; the dashboard caps the color scale at 4 per 100K so these do not hide differences elsewhere.

## Tools

Python (pandas), SQL (SQLite), Tableau Public

## Data sources

- Centers for Medicare & Medicaid Services, [Hospital General Information](https://catalog.data.gov/dataset/hospital-general-information)
- U.S. Census Bureau, [County Population Totals and Components of Change: 2020–2025](https://www.census.gov/data/tables/time-series/demo/popest/2020s-counties-total.html)

---
Author: Xinyao Liu · MS in Information Technology, Northwestern University
