# Healthcare Data Pipeline on Google Cloud (BigQuery)

![Data pipeline tests](https://github.com/yukta31/healthcare-data-pipeline/actions/workflows/tests.yml/badge.svg)

An end-to-end data pipeline that loads public CMS Medicare hospital data into Google BigQuery, cleans and validates it, models it as a layered warehouse with dbt, and answers real questions about emergency room performance with SQL.

## Pipeline
```
CMS CSV files → Python (pandas) clean + validate → BigQuery (raw) → dbt (staging → marts) → SQL analysis
   (Extract)            (Transform)                  (Load)            (Model + Test)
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

## Production patterns
- **Partitioned + clustered table:** `timely_care_partitioned` is partitioned by `load_date` and clustered by `measure_id`, `facility_id`. Partitioning by historical business dates conflicted with the sandbox's 60-day partition expiration, so the table is partitioned by load date, the common pattern for incremental pipelines.
- **Measured, not assumed:** at 23 MB the table fits in a single storage block, so clustering showed no scan reduction yet (3.4 MB vs 4.63 MB); the benefit appears as data grows into gigabytes and accumulates daily loads.
- **Idempotent incremental load (`incremental_load.py`):** new data lands in a staging table, then the target is rebuilt keeping only the newest row per (`facility_id`, `measure_id`, `start_date`) using `ROW_NUMBER()`. Running it twice leaves 161,313 rows with 0 duplicates (`sql/07_duplicate_check.sql`).

## dbt data model (`/healthcare_dbt`)
Transformations are modeled in dbt as a layered warehouse in BigQuery:

![dbt lineage graph](docs/dbt_lineage.png)

| Layer | Models | Materialized as |
|---|---|---|
| Sources | `healthcare.hospitals`, `healthcare.timely_care_partitioned` | Raw tables loaded by Python |
| Staging | `stg_hospitals`, `stg_timely_care` | Views (cleaned, renamed) |
| Marts | `dim_hospitals` (5.4K rows), `fct_ed_wait_times` (4.1K rows) | Tables (dimensional model) |
| Reporting | `mart_state_ed_summary` (53 rows) | Table, ready for analysts |

**dbt tests (8, all passing):** `unique` and `not_null` on primary keys, `accepted_values` on the rating band, and a `relationships` test confirming every ER fact maps to a real hospital.
## Rating history: SCD Type 2 (`dim_hospitals_history`)
Four real yearly CMS snapshots (2023 to 2026, from the CMS data archive, loaded by `load_history.py`) are collapsed into a Type 2 slowly changing dimension: one row per version of each hospital's star rating, with `valid_from`, `valid_to`, and `is_current`. Hospitals that drop out of CMS data get a closed final version.

- 21,689 snapshot rows → 10,400 versions
- Custom dbt tests: exactly one current version per hospital, and no overlapping versions

**Findings (`sql/08_rating_history.sql`):**
- 2,807 of 5,693 hospitals (49%) changed rating at least once in three years; 258 dropped out of CMS data
- Among hospitals rated at both ends: 853 improved, 899 declined, 1,414 unchanged
- Largest drops include hospitals that fell from 5 stars to 1

## SQL analysis (`/sql`)
| File | Concepts |
|---|---|
| `01_data_quality.sql` | Row counts, null checks, LEFT JOIN orphan check |
| `02_ed_wait_by_state.sql` | CTE, JOIN, GROUP BY, HAVING, grain check |
| `03_fastest_er_per_state.sql` | `ROW_NUMBER()` window function, QUALIFY |
| `04_rating_vs_ed_time.sql` | Multi-step CTEs answering a business question |
| `05_er_outliers_vs_state.sql` | `AVG()`/`STDDEV()` window functions, z-score outliers |
| `06_partitioned_table.sql` | Partitioned + clustered table DDL |
| `07_duplicate_check.sql` | Idempotency check on the incremental load |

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

python load.py                 # full load of raw tables
python incremental_load.py     # idempotent incremental load
python -m pytest -v            # data-quality tests

cd healthcare_dbt
dbt build                      # build all models and run dbt tests
dbt docs generate && dbt docs serve
```

## Tech
Python, pandas, Google BigQuery, SQL, dbt, pytest, GitHub Actions CI, Google Cloud (service account auth)