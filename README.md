# Healthcare Data Pipeline on Google Cloud (BigQuery)
![Data pipeline tests](https://github.com/yukta31/healthcare-data-pipeline/actions/workflows/tests.yml/badge.svg)
An end-to-end ETL pipeline that loads public CMS Medicare hospital data into Google BigQuery, cleans and validates it, and answers real questions about emergency room performance with SQL.

## Pipeline
```
CMS CSV files  →  Python (pandas) clean + validate  →  BigQuery  →  SQL analysis
  (Extract)              (Transform)                    (Load)
```

## Data
- **Hospital General Information**: 5,435 hospitals (name, state, type, ownership, CMS star rating)
- **Timely and Effective Care**: 161,313 quality-measure records
- Source: [data.cms.gov](https://data.cms.gov/provider-data)

## What it does
- **Extract:** reads raw CMS CSVs with pandas (as text, to keep IDs like `010001` intact)
- **Transform:** renames columns for BigQuery, converts "Not Available" to proper nulls, parses scores and dates, removes duplicates, and prints a data-quality report
- **Load:** creates the BigQuery dataset and loads both tables with the BigQuery Python client
- **Test:** 9 pytest data-quality tests, including a referential-integrity check on the real data
- **CI:** GitHub Actions runs the test suite automatically on every push to `main`

## Data quality findings
- 2,269 of 5,435 hospitals (42%) have no CMS star rating
- 97,764 of 161,313 care records (61%) have no numeric score; the original text is kept in `score_raw`
- 0 duplicate hospitals and 0 orphan care records (every record matches a hospital)

## SQL analysis (`/sql`)
| File | Concepts |
|---|---|
| `01_data_quality.sql` | Row counts, null checks, LEFT JOIN orphan check |
| `02_ed_wait_by_state.sql` | CTE, JOIN, GROUP BY, HAVING |
| `03_fastest_er_per_state.sql` | `ROW_NUMBER()` window function, QUALIFY |
| `04_rating_vs_ed_time.sql` | Multi-step CTEs answering a business question |
| `05_er_outliers_vs_state.sql` | `AVG()`/`STDDEV()` window functions, z-score outliers |

## Key insights
- **Star ratings barely predict ER speed:** across ~2,950 rated hospitals, average ER time ranged only 168 to 176 minutes by star rating, and 5-star hospitals were no faster than 1-star.
- **148 hospitals are ER-time outliers** (z-score ≥ 2 vs. their state's average), mostly large academic medical centers, which suggests segmenting by hospital size before comparing.
- **Maryland has the longest average ER time** (240 minutes) among states with 10+ reporting hospitals.

## Run it
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
# add your own Google Cloud service account key as gcp-key.json
python load.py
python -m pytest -v
```

## Tech
Python, pandas, Google BigQuery, SQL, pytest, Google Cloud (service account auth)