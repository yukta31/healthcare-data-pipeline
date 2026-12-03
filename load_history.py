import os
import glob
import pandas as pd
from google.cloud import bigquery

from transform import clean_hospitals

os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "gcp-key.json"

PROJECT_ID = "triple-circle-516618-c7"
TABLE_ID = f"{PROJECT_ID}.healthcare.hospital_snapshots"


def read_snapshot(path):
    """Read one yearly CMS snapshot, clean it, and stamp it with its release date."""
    # File names look like hospitals_2024_10.csv -> snapshot date 2024-10-01
    name = os.path.basename(path).replace(".csv", "")
    _, year, month = name.split("_")
    snapshot_date = pd.Timestamp(year=int(year), month=int(month), day=1).date()

    raw = pd.read_csv(path, dtype=str)
    clean = clean_hospitals(raw)
    clean["snapshot_date"] = snapshot_date
    print(f"{name}: {len(clean)} hospitals, snapshot_date={snapshot_date}")
    return clean


if __name__ == "__main__":
    files = sorted(glob.glob("data/history/hospitals_*.csv"))
    snapshots = pd.concat([read_snapshot(f) for f in files], ignore_index=True)
    print(f"Total rows across all snapshots: {len(snapshots)}")

    client = bigquery.Client(project=PROJECT_ID)
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    client.load_table_from_dataframe(snapshots, TABLE_ID, job_config=job_config).result()
    print(f"Loaded {client.get_table(TABLE_ID).num_rows} rows into {TABLE_ID}")
    