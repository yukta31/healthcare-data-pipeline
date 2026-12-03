import os
import pandas as pd
from google.cloud import bigquery

from transform import clean_hospitals, clean_care

# Use the service account key to log in to Google Cloud
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "gcp-key.json"

PROJECT_ID = "triple-circle-516618-c7"
DATASET_ID = "healthcare"


def create_dataset(client):
    """Create the BigQuery dataset if it does not exist yet."""
    dataset = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset.location = "US"
    client.create_dataset(dataset, exists_ok=True)
    print(f"Dataset ready: {DATASET_ID}")


def load_table(client, df, table_name):
    """Upload a DataFrame to BigQuery, replacing the table if it already exists."""
    table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
    job.result()  # wait until the upload finishes
    table = client.get_table(table_id)
    print(f"Loaded {table.num_rows} rows into {table_id}")


if __name__ == "__main__":
    # Extract
    hospitals = pd.read_csv("data/hospital_general_information.csv", dtype=str)
    care = pd.read_csv("data/timely_effective_care.csv", dtype=str)

    # Transform
    hospitals_clean = clean_hospitals(hospitals)
    care_clean = clean_care(care)

    # Load
    client = bigquery.Client(project=PROJECT_ID)
    create_dataset(client)
    load_table(client, hospitals_clean, "hospitals")
    load_table(client, care_clean, "timely_care")
    print("Pipeline finished.")