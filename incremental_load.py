import os
import pandas as pd
from google.cloud import bigquery

from transform import clean_care

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "gcp-key.json"

PROJECT_ID = "triple-circle-516618-c7"
DATASET = f"{PROJECT_ID}.healthcare"
STAGING = f"{DATASET}.timely_care_staging"
TARGET = f"{DATASET}.timely_care_partitioned"


def load_staging(client, df):
    """Step 1: load today's cleaned data into a staging table (replaced each run)."""
    df = df.copy()
    df["load_date"] = pd.Timestamp.today().date()
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    client.load_table_from_dataframe(df, STAGING, job_config=job_config).result()
    print(f"Staging loaded: {len(df)} rows")


def upsert_into_target(client):
    """Step 2: rebuild the target keeping only the newest row for each record key."""
    sql = f"""
    CREATE OR REPLACE TABLE `{TARGET}`
    PARTITION BY load_date
    CLUSTER BY measure_id, facility_id
    AS
    SELECT * EXCEPT(row_rank)
    FROM (
      SELECT
        *,
        ROW_NUMBER() OVER (
          PARTITION BY facility_id, measure_id, start_date
          ORDER BY load_date DESC
        ) AS row_rank
      FROM (
        SELECT * FROM `{TARGET}`
        UNION ALL
        SELECT * FROM `{STAGING}`
      )
    )
    WHERE row_rank = 1
    """
    client.query(sql).result()
    rows = client.get_table(TARGET).num_rows
    print(f"Target rebuilt: {rows} rows (no duplicates)")


if __name__ == "__main__":
    care = clean_care(pd.read_csv("data/timely_effective_care.csv", dtype=str))
    client = bigquery.Client(project=PROJECT_ID)
    load_staging(client, care)
    upsert_into_target(client)